"""Supervise bounded B5 sessions in an already-entered, approved observer namespace."""

from __future__ import annotations

import argparse
import ctypes
from dataclasses import asdict, dataclass
import fcntl
import hashlib
import json
import multiprocessing
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import socket
import stat
import subprocess
import sys
import time
from uuid import uuid4

from homenet_aiss.ingestion.packet_types import CaptureEvent, CaptureSessionRecord, PacketMetadata, get_utc_timestamp_iso

NAMESPACE = Path("/run/netns/hn-aiss-observer")
BOOT_ID = Path("/proc/sys/kernel/random/boot_id")
INTERFACE = "ha-o0"
LINKS = {"lo", "ha-o0", "ha-o1", "br-ha0"}
FILTER = "ip and icmp and host 10.250.42.10 and host 10.250.42.20"
IP = "/usr/bin/ip"
QUEUE_SIZE = 512
ROTATE_BYTES = 1024 * 1024
HARD_BYTES = 2 * ROTATE_BYTES
DISK_RESERVE = 16 * HARD_BYTES
MAX_FAILURES = 3
MAX_METADATA = 8192
SESSION_ID = re.compile(r"HN-AISS-MON-[0-9a-f]{32}")



@dataclass(frozen=True)
class Scope:
    host_inode: int
    observer_inode: int
    capture_ifindex: int
    bridge_ifindex: int
    peer_ifindex: int
    boot_id: str

    def check_identity(self) -> None:
        if BOOT_ID.read_text().strip() != self.boot_id:
            raise ValueError("observer approval belongs to another boot")
        pin = NAMESPACE.lstat()
        if (pin.st_uid != 0 or not stat.S_ISREG(pin.st_mode)
                or pin.st_ino != self.observer_inode
                or os.stat("/proc/self/ns/net").st_ino != self.observer_inode
                or self.observer_inode == self.host_inode):
            raise ValueError("observer namespace identity does not match approval")
        for name, index in ((INTERFACE, self.capture_ifindex), ("ha-o1", self.peer_ifindex),
                            ("br-ha0", self.bridge_ifindex)):
            if socket.if_nametoindex(name) != index:
                raise ValueError("observer interface identity does not match approval")

    def verify(self) -> None:
        self.check_identity()

        def inventory(*args):
            out = subprocess.run([IP, "-j", *args], check=True, capture_output=True, timeout=3)
            return json.loads(out.stdout)

        links = {row["ifname"]: row for row in inventory("-d", "link", "show")}
        if set(links) != LINKS:
            raise ValueError("observer interface inventory differs from approved topology")
        bridge = links["br-ha0"]
        if ("UP" not in bridge["flags"] or bridge.get("linkinfo", {}).get("info_kind") != "bridge"):
            raise ValueError("observer bridge differs from approved topology")
        for name in (INTERFACE, "ha-o1"):
            link = links[name]
            if (link.get("master") != "br-ha0" or "LOWER_UP" not in link["flags"]
                    or "link_netnsid" not in link or link.get("linkinfo", {}).get("info_kind") != "veth"):
                raise ValueError("observer bridge port differs from approved topology")
        for link in inventory("addr", "show"):
            if link["ifname"] != "lo" and any(addr.get("scope") != "link" or addr["family"] != "inet6"
                                              for addr in link["addr_info"]):
                raise ValueError("observer has an unexpected address")
        for family in ("-4", "-6"):
            for route in inventory(family, "route", "show", "table", "all"):
                dst, dev = route.get("dst", ""), route.get("dev")
                if (route.get("gateway") or route.get("nexthops") or dev not in LINKS
                        or not dst.startswith(("127.", "::1", "fe80:", "ff00:"))):
                    raise ValueError("observer has an unexpected route")
        self.check_identity()


def read_metadata(path: Path) -> dict:
    if path.resolve() != path:
        raise ValueError("untrusted monitoring metadata path")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid()
                or info.st_mode & 0o022 or info.st_size > MAX_METADATA):
            raise ValueError("untrusted monitoring metadata")
        result = json.loads(stream.read(MAX_METADATA + 1))
    if not isinstance(result, dict):
        raise ValueError("invalid monitoring metadata")
    return result


def check_root(root: Path) -> None:
    if root.resolve() != root or not root.is_relative_to(Path.home().resolve()) or root == Path.home().resolve():
        raise ValueError("monitor spool must be a canonical directory under the operator home")
    info = root.stat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError("monitor spool must be private and owned by the collector user")


def sync_directory(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_metadata(path: Path, data: dict) -> None:
    payload = json.dumps(data, allow_nan=False) + "\n"
    if len(payload.encode()) > MAX_METADATA:
        raise ValueError("monitoring metadata exceeds limit")
    temporary = path.with_suffix(".tmp")
    with temporary.open("x", encoding="utf-8") as out:
        out.write(payload)
        out.flush()
        os.fsync(out.fileno())
    temporary.replace(path)
    sync_directory(path.parent)


def capture_worker(scope, ready, stop, parent_pid, path, session_id, commit):
    # A child must not survive supervisor death, including the fork/setup race.
    if ctypes.CDLL(None, use_errno=True).prctl(1, signal.SIGKILL, 0, 0, 0) != 0:
        raise RuntimeError("failed to arm parent-death signal")
    if os.getppid() != parent_pid:
        return
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    resource.setrlimit(resource.RLIMIT_FSIZE, (HARD_BYTES, HARD_BYTES))
    scope.verify()
    from scapy.sendrecv import AsyncSniffer
    from homenet_aiss.ingestion.sniffer import LiveSniffer

    # Exclusive creation in an exclusive session directory. B5 then appends to its own file.
    path.touch(mode=0o600, exist_ok=False)
    driver = None

    def make_sniffer(**kwargs):
        nonlocal driver
        driver = AsyncSniffer(**kwargs, started_callback=ready.set)
        return driver

    collector = LiveSniffer(INTERFACE, FILTER, session_id, path, queue_size=QUEUE_SIZE,
                            git_commit_sha=commit, sniffer_factory=make_sniffer)
    try:
        collector.start()
        while not stop.wait(0.1):
            if not collector.is_running or (driver.thread and not driver.thread.is_alive()):
                raise RuntimeError("B5 producer or consumer stopped unexpectedly")
    finally:
        collector.stop()


def seal(path: Path, session_id: str, commit: str) -> dict:
    with path.open("rb") as stream:
        raw = stream.read(HARD_BYTES + 1)
        os.fsync(stream.fileno())
    if not raw.endswith(b"\n") or len(raw) > HARD_BYTES:
        raise ValueError("capture log is incomplete or over budget")
    events = [CaptureEvent.model_validate_json(line) for line in raw.splitlines()]
    if (len(events) < 2 or events[0].event_type != "SESSION_START" or events[-1].event_type != "SESSION_STOP"
            or any(event.capture_session_id != session_id for event in events)
            or any(event.event_type in {"SESSION_START", "SESSION_STOP"} for event in events[1:-1])):
        raise ValueError("capture log has invalid session boundaries")
    for event in (events[0], events[-1]):
        record = CaptureSessionRecord.model_validate(event.data)
        if (record.capture_session_id, record.git_commit_sha, record.capture_interface, record.configured_filter) != (
            session_id, commit, INTERFACE, FILTER
        ):
            raise ValueError("capture provenance does not match monitoring session")
    if not record.stop_timestamp_utc:
        raise ValueError("capture footer missing stop timestamp")
    packets = [PacketMetadata.model_validate(event.data) for event in events if event.event_type == "PACKET_OBSERVED"]
    if any((packet.capture_session_id, packet.interface) != (session_id, INTERFACE) for packet in packets):
        raise ValueError("packet provenance does not match monitoring session")
    if sum(packet.parse_status == "PARSED" for packet in packets) != record.observed_packet_count:
        raise ValueError("capture footer count differs from packet log")
    path.chmod(0o400)
    return {"sha256": hashlib.sha256(raw).hexdigest(), "log_bytes": len(raw),
            "session": record.model_dump()}


class Supervisor:
    """Single writer. Failed and completed sessions both consume retention capacity."""

    def __init__(self, root, scope, commit, seconds=60, retain=64, *, worker=capture_worker):
        self.root, self.scope, self.commit = root, scope, commit
        self.seconds, self.retain, self.worker = seconds, retain, worker
        self.context = multiprocessing.get_context("fork")
        self.shutdown = False
        self.transitions = []
        self.state = {
            "source": "LIVE_PACKET_OBSERVATION", "git_commit_sha": commit, "interface": INTERFACE,
            "filter": FILTER, "session_id": None, "state": "STOPPED", "reason": "INITIAL",
            "consecutive_failures": 0, "completed_sessions": 0, "failed_sessions": 0,
            "session_seconds": seconds, "retention_sessions": retain, "hard_session_bytes": HARD_BYTES,
            "queue_capacity": QUEUE_SIZE, "last_capture": None,
        }

    def publish(self, state, reason):
        stamp = get_utc_timestamp_iso()
        if (state, reason) != (self.state["state"], self.state["reason"]):
            self.transitions.append({"state": state, "reason": reason, "utc": stamp})
        self.state.update(state=state, reason=reason, updated_utc=stamp)
        write_metadata(self.root / "state.json", self.state)

    def _run(self, limit):
        sessions = self.root / "sessions"
        sessions.mkdir(mode=0o700, exist_ok=True)
        if sessions.resolve() != sessions or sessions.stat().st_uid != os.getuid() or sessions.stat().st_mode & 0o077:
            raise ValueError("untrusted sessions directory")
        prior = list(sessions.iterdir())
        if any(not SESSION_ID.fullmatch(path.name) or not path.is_dir() or path.is_symlink() for path in prior):
            raise ValueError("unexpected monitoring spool contents")
        for directory in sorted(prior, key=lambda path: path.stat().st_mtime_ns):
            receipt_path = directory / "receipt.json"
            if receipt_path.exists():
                receipt = read_metadata(receipt_path)
            else:
                (directory / "receipt.tmp").unlink(missing_ok=True)
                self.state["session_id"] = directory.name
                self.publish("RECOVERING", "PREVIOUS_SESSION_INTERRUPTED")
                receipt = {"outcome": "FAILED", "reason": "PREVIOUS_SESSION_INTERRUPTED",
                           "session_id": directory.name, "recorded_utc": get_utc_timestamp_iso(),
                           "transitions": self.transitions[-1:]}
                write_metadata(receipt_path, receipt)
            if receipt["outcome"] == "STOPPED":
                self.state["completed_sessions"] += 1
                self.state["consecutive_failures"] = 0
                self.state["last_capture"] = receipt["capture"]
            elif receipt["outcome"] == "FAILED":
                self.state["failed_sessions"] += 1
                self.state["consecutive_failures"] += 1
            else:
                raise ValueError("invalid monitoring receipt outcome")
        if self.state["consecutive_failures"] >= MAX_FAILURES:
            self.publish("FAILED", "RESTART_BUDGET_EXHAUSTED")
            return 1

        attempts = 0
        while not self.shutdown and (limit is None or attempts < limit):
            if len(prior) + attempts >= self.retain or shutil.disk_usage(self.root).free < DISK_RESERVE:
                self.publish("FAILED", "RETENTION_LIMIT" if len(prior) + attempts >= self.retain else "DISK_RESERVE")
                return 1
            try:
                self.scope.verify()
            except Exception:
                self.publish("FAILED", "SCOPE_VALIDATION_FAILED")
                raise
            if self.shutdown:
                break
            attempts += 1
            completed = self.run_session(sessions)
            if not completed:
                if self.state["consecutive_failures"] >= MAX_FAILURES:
                    self.publish("FAILED", "RESTART_BUDGET_EXHAUSTED")
                    return 1
                if self.shutdown or (limit is not None and attempts >= limit):
                    break
                self.publish("RECOVERING", "BACKOFF")
                until = time.monotonic() + 2 ** self.state["consecutive_failures"]
                while not self.shutdown and time.monotonic() < until:
                    time.sleep(0.1)
        return 0 if self.state["consecutive_failures"] == 0 else 1

    def run(self, limit=None):
        check_root(self.root)
        allowed = {".lock", "config.json", "config.tmp", "state.json", "state.tmp", "sessions"}
        if any(path.name not in allowed for path in self.root.iterdir()):
            raise ValueError("monitoring requires a dedicated spool")
        lock_path = self.root / ".lock"
        with os.fdopen(os.open(lock_path, os.O_CREAT | os.O_NOFOLLOW | os.O_RDWR, 0o600), "rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            config = {**asdict(self.scope), **{key: self.state[key] for key in (
                "git_commit_sha", "interface", "filter", "session_seconds", "retention_sessions",
                "hard_session_bytes", "queue_capacity",
            )}}
            config_path = self.root / "config.json"
            if config_path.exists():
                if read_metadata(config_path) != config:
                    raise ValueError("monitoring config differs from spool provenance")
            else:
                if (self.root / "sessions").exists() or (self.root / "state.json").exists():
                    raise ValueError("existing monitoring spool missing config")
                (self.root / "config.tmp").unlink(missing_ok=True)
                write_metadata(config_path, config)
            (self.root / "state.tmp").unlink(missing_ok=True)
            return self._run(limit)

    def run_session(self, sessions):
        session_id = "HN-AISS-MON-" + uuid4().hex
        directory = sessions / session_id
        directory.mkdir(mode=0o700)
        sync_directory(sessions)
        path = directory / "capture.jsonl"
        self.state["session_id"] = session_id
        self.transitions.clear()
        self.publish("STARTING", "OPENING_B5")
        ready, stop = self.context.Event(), self.context.Event()
        child = self.context.Process(target=self.worker, args=(self.scope, ready, stop, os.getpid(),
                                                               path, session_id, self.commit))
        failure = None
        reason = "TIME_ROTATION"
        started = time.monotonic()
        next_health = started
        running = False
        try:
            child.start()
            while not self.shutdown:
                now = time.monotonic()
                if child.exitcode is not None:
                    raise RuntimeError("B5_EXITED_UNEXPECTEDLY")
                if ready.is_set() and not running:
                    running = True
                    started = now
                    self.publish("RUNNING", "B5_READY")
                if now >= next_health:
                    self.scope.check_identity()
                    if shutil.disk_usage(self.root).free < DISK_RESERVE:
                        raise RuntimeError("DISK_RESERVE_DURING_CAPTURE")
                    if running:
                        self.publish("RUNNING", "B5_READY")
                    next_health = now + 2
                if not running and now - started >= 12:
                    raise RuntimeError("B5_READINESS_TIMEOUT")
                if running and path.exists() and path.stat().st_size >= ROTATE_BYTES:
                    reason = "SIZE_ROTATION"
                    break
                if running and now - started >= self.seconds:
                    break
                time.sleep(0.1)
            if self.shutdown:
                reason = "OPERATOR_STOP"
        except Exception as error:
            print(f"monitor session {session_id}: {error}", file=sys.stderr, flush=True)
            failure = str(error) if type(error) is RuntimeError else "SESSION_SCOPE_OR_IO_ERROR"
        finally:
            if child.pid is not None:
                try:
                    self.publish("STOPPING", failure or reason)
                finally:
                    stop.set()
                    child.join(5)
                    if child.is_alive():
                        child.kill()
                        child.join(2)
                        failure = "B5_STOP_TIMEOUT"
                    if child.is_alive():
                        raise RuntimeError("B5_WORKER_KILL_UNCONFIRMED")
                    if child.exitcode != 0:
                        failure = failure or "B5_NONZERO_EXIT"
                    child.close()
        capture = None
        if failure is None and not ready.is_set():
            failure = "B5_READINESS_UNCONFIRMED"
        if failure is None:
            try:
                capture = seal(path, session_id, self.commit)
            except Exception as error:
                print(f"monitor seal {session_id}: {error}", file=sys.stderr, flush=True)
                failure = "CAPTURE_NOT_FINALIZED"
        outcome = "FAILED" if failure else "STOPPED"
        recorded = get_utc_timestamp_iso()
        transitions = self.transitions + [{"state": outcome, "reason": failure or reason, "utc": recorded}]
        receipt = {"session_id": session_id, "outcome": outcome, "reason": failure or reason,
                   "recorded_utc": recorded, "capture": capture, "transitions": transitions}
        write_metadata(directory / "receipt.json", receipt)
        if failure:
            self.state["failed_sessions"] += 1
            self.state["consecutive_failures"] += 1
        else:
            self.state["completed_sessions"] += 1
            self.state["consecutive_failures"] = 0
            self.state["last_capture"] = capture
        self.publish(outcome, failure or reason)
        return failure is None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spool", required=True, type=Path)
    for option in ("host-inode", "observer-inode", "capture-ifindex", "bridge-ifindex", "peer-ifindex"):
        parser.add_argument("--" + option, required=True, type=int)
    parser.add_argument("--boot-id", required=True)
    parser.add_argument("--git-commit", required=True)
    parser.add_argument("--session-seconds", type=int, default=60)
    parser.add_argument("--retain-sessions", type=int, default=64)
    args = parser.parse_args(argv)
    if (not re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", args.boot_id)
            or not re.fullmatch(r"[0-9a-f]{40}", args.git_commit) or not 1 <= args.session_seconds <= 3600
            or not 1 <= args.retain_sessions <= 256):
        parser.error("boot identity, commit and bounded session parameters required")
    from homenet_aiss.ingestion.sniffer import get_git_commit_sha

    if (not Path(__file__).resolve().is_relative_to(Path.cwd() / "src")
            or get_git_commit_sha() != args.git_commit):
        parser.error("working directory must be the reviewed Git checkout")
    os.umask(0o077)
    scope = Scope(args.host_inode, args.observer_inode, args.capture_ifindex, args.bridge_ifindex,
                  args.peer_ifindex, args.boot_id)
    if min(scope.host_inode, scope.observer_inode, scope.capture_ifindex, scope.bridge_ifindex, scope.peer_ifindex) <= 0:
        parser.error("approved namespace inodes and interface indices must be positive")
    supervisor = Supervisor(args.spool, scope, args.git_commit, args.session_seconds, args.retain_sessions)
    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, lambda *_: setattr(supervisor, "shutdown", True))
    try:
        return supervisor.run()
    except Exception as error:
        print(f"monitor stopped: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
