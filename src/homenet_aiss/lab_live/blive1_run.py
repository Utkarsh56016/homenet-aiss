"""Guarded bounded capture prototype for a separately authorized lab.

A finalized receipt records instrumentation claims. It does not authorize R2
or establish live qualification.
"""
from __future__ import annotations

import argparse
import ctypes
from dataclasses import asdict
import hashlib
import json
import multiprocessing
import os
from pathlib import Path
import queue
import re
import signal
import stat
import sys
import time

from scapy.layers.inet import IP
from scapy.layers.l2 import Ether

from homenet_aiss.ingestion.monitor import FILTER, Scope as ObserverScope
from .b1_contract import Binding, canonical_bytes, digest
from .blive0_contract import ClockSample, Frame, Receipt, Scope
from .blive1_pcap import RestrictedPcap
from .blive1_integrity import verify_committed_files, verify_executable, verify_host_anchor
from .blive1_runtime_inventory import current_process_snapshot

SOURCE_PATHS = (
    "src/homenet_aiss/lab_live/blive1_run.py",
    "src/homenet_aiss/lab_live/blive1_pcap.py",
    "src/homenet_aiss/lab_live/blive1_integrity.py",
    "src/homenet_aiss/lab_live/blive1_runtime_inventory.py",
    "src/homenet_aiss/lab_live/b1_contract.py",
    "src/homenet_aiss/lab_live/blive0_contract.py",
    "src/homenet_aiss/ingestion/monitor.py",
)

MAX_EVENTS = 4096
MAX_BYTES = 2 * 1024 * 1024
QUEUE_SIZE = 512
DRAIN_LIMIT = 512
DRAIN_SECONDS = 0.1
CLOCK_JUMP_NS = 20_000_000
ENDPOINTS = frozenset(("10.250.42.10", "10.250.42.20"))


def clock_sample():
    before = time.monotonic_ns()
    utc = time.time_ns()
    boot = time.clock_gettime_ns(time.CLOCK_BOOTTIME)
    after = time.monotonic_ns()
    return {"utc_ns": utc, "monotonic_ns": before,
            "boottime_ns": boot, "uncertainty_ns": after - before}


def _boundary(sample):
    return ClockSample(sample["utc_ns"], sample["monotonic_ns"], sample["boottime_ns"])


def _clock_ok(previous, current):
    mono = current["monotonic_ns"] - previous["monotonic_ns"]
    if mono < 0 or current["uncertainty_ns"] > CLOCK_JUMP_NS:
        raise ValueError("clock sampling or monotonic continuity failure")
    uncertainty = previous["uncertainty_ns"] + current["uncertainty_ns"]
    for key in ("utc_ns", "boottime_ns"):
        if abs((current[key] - previous[key]) - mono) > CLOCK_JUMP_NS + uncertainty:
            raise ValueError("clock jump or suspend detected")


def _host_check(scope, host_fd=None):
    if host_fd is None:
        raise ValueError("externally pinned host namespace descriptor required; PID 1 is not assumed")
    verify_host_anchor(host_fd, scope.host_inode, scope.observer_inode)
    scope.check_identity()


def _parse(packet, ordinal, enqueue_ns, bindings):
    raw = packet.data
    if packet.captured_length != len(raw) or len(raw) != packet.original_length or len(raw) < 42:
        raise ValueError("truncated or inconsistent frame")
    ethernet = Ether(raw)
    if ethernet.type != 0x0800 or IP not in ethernet:
        raise ValueError("not Ethernet IPv4")
    ip = ethernet[IP]
    if (frozenset((ip.src, ip.dst)) != ENDPOINTS or ip.proto != 1 or ip.frag
            or int(ip.flags) & 5 or ip.ihl is None or ip.ihl < 5
            or ip.len is None or ip.len < ip.ihl * 4 + 8 or ip.len > len(raw) - 14):
        raise ValueError("packet outside approved scope")
    for mac, address in ((ethernet.src, ip.src), (ethernet.dst, ip.dst)):
        matching = [binding for binding in bindings if binding["mac"] == mac and binding["ip"] == address
                    and binding["valid_from_ns"] <= packet.event_time_ns < binding["valid_until_ns"]]
        if len(matching) != 1:
            raise ValueError("packet device binding missing or ambiguous")
    return Frame(ordinal, packet.event_time_ns, enqueue_ns, len(raw), packet.original_length,
                 ethernet.src, ethernet.dst, ip.src, ip.dst,
                 frame_sha256=hashlib.sha256(raw).hexdigest())


def _write_file(directory, name, data):
    path = directory / (name + ".partial")
    with path.open("xb") as target:
        target.write(data)
        target.flush()
        os.fsync(target.fileno())
    # link refuses to replace a previously finalized artifact.
    os.link(path, directory / name)
    directory_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)


def _capture(options):
    scope = ObserverScope(options["host_inode"], options["observer_inode"], options["ifindex"],
                          options["bridge_ifindex"], options["peer_ifindex"], options["boot_id"])
    def check_host():
        # The omitted descriptor branch exists for rootless fake-backend tests.
        if "host_fd" in options:
            _host_check(scope, options["host_fd"])
        else:
            _host_check(scope)

    check_host()
    if "library_fd" in options:
        source = RestrictedPcap(scope, options["library_fd"], options["library_sha256"])
    else:
        source = RestrictedPcap(scope)
    ready = stopped = None
    samples = []
    events = []
    total_bytes = 0
    previous_event_ns = None
    delivered = 0
    late_packets = 0
    drain_reads = 0
    packet_queue = queue.Queue(maxsize=QUEUE_SIZE)
    source.open()
    try:
        runtime_after_open = current_process_snapshot()
        check_host()
        ready = clock_sample()
        previous = ready
        samples.append(ready)
        deadline = ready["monotonic_ns"] + options["duration"] * 1_000_000_000
        while True:
            now = clock_sample()
            _clock_ok(previous, now)
            previous = now
            samples.append(now)
            if len(samples) > 8192:
                raise ValueError("clock sample capacity exceeded")
            remaining = deadline - now["monotonic_ns"]
            if remaining <= 0:
                break
            packet = source.read(min(0.1, remaining / 1_000_000_000))
            if packet is None:
                continue
            delivered += 1
            if previous_event_ns is not None and packet.event_time_ns < previous_event_ns:
                raise ValueError("capture event timestamp reversed")
            previous_event_ns = packet.event_time_ns
            check_host()
            ordinal = delivered - 1
            total_bytes += packet.captured_length
            if delivered > MAX_EVENTS or total_bytes > MAX_BYTES:
                raise ValueError("packet capacity exceeded")
            enqueue = clock_sample()
            _clock_ok(previous, enqueue)
            previous = enqueue
            if not ready["utc_ns"] <= packet.event_time_ns <= enqueue["utc_ns"] + enqueue["uncertainty_ns"]:
                raise ValueError("packet timestamp outside observed capture interval")
            try:
                packet_queue.put_nowait((ordinal, enqueue["monotonic_ns"], packet))
            except queue.Full as exc:
                raise ValueError("packet queue overflow") from exc
            index, timestamp, item = packet_queue.get_nowait()
            events.append(_parse(item, index, timestamp, options["bindings"]))
        # This boundary is a stop request, not proof that the socket stopped
        # accepting packets. A bounded drain can recover already-buffered frames
        # but cannot establish that the capture buffers are complete.
        stopped = clock_sample()
        _clock_ok(previous, stopped)
        samples.append(stopped)
        drain_deadline = time.monotonic() + DRAIN_SECONDS
        while drain_reads < DRAIN_LIMIT and time.monotonic() < drain_deadline:
            packet = source.read(0)
            drain_reads += 1
            if packet is None:
                break
            delivered += 1
            total_bytes += packet.captured_length
            if delivered > MAX_EVENTS or total_bytes > MAX_BYTES:
                raise ValueError("packet capacity exceeded during drain")
            if previous_event_ns is not None and packet.event_time_ns < previous_event_ns:
                raise ValueError("capture event timestamp reversed during drain")
            previous_event_ns = packet.event_time_ns
            if packet.event_time_ns > stopped["utc_ns"]:
                late_packets += 1
                continue
            if packet.event_time_ns < ready["utc_ns"]:
                raise ValueError("drained timestamp precedes capture readiness")
            events.append(_parse(packet, delivered - 1, stopped["monotonic_ns"], options["bindings"]))
        check_host()
        stats = source.stats()
    finally:
        source.close()
    runtime_after_close = current_process_snapshot()
    output = Path(options["output"])
    event_bytes = b"".join(canonical_bytes(asdict(event)) + b"\n" for event in events)
    scope_record = Scope(options["boot_id"], options["observer_inode"], options["ifindex"], "ha-o0",
                         "libpcap-host-nanosecond", "UNKNOWN", 1, 65535,
                         hashlib.sha256(FILTER.encode()).hexdigest(), options["binding_sha256"])
    legacy = asdict(Receipt(options["segment_id"], scope_record, "0" * 64, options["commit"],
                            _boundary(ready), _boundary(stopped), stats["kernel_drops"],
                            0, 0, len(events), purpose="OFFLINE_REVIEW"))
    legacy.pop("pcap_sha256")
    metadata = {"receipt": legacy, "clock_samples": samples, "socket_stats": stats,
                "lifecycle": ["RUNNING", "STOP_REQUESTED", "BOUNDED_DRAIN", "CLOSED", "INCONCLUSIVE"],
                "stop_reason": "DURATION_ELAPSED",
                "delivered_to_application": delivered,
                "persisted_frame_count": len(events),
                "application_queue_drops": 0,
                "late_packets_after_stop": late_packets,
                "drain_reads": drain_reads,
                "buffered_or_unaccounted_at_shutdown": "UNKNOWN",
                "capture_completeness": "UNKNOWN",
                "dependency_integrity": "UNKNOWN",
                "timestamp_claims": {
                    "type_requested": "PCAP_TSTAMP_HOST",
                    "precision_requested_ns": 1,
                    "clock_origin_verified": False,
                    "utc_alignment_verified": False,
                    "timestamp_accuracy_ns": None,
                    "source": "LIBPCAP_REQUEST_NOT_INDEPENDENT_CLOCK_PROOF",
                },
                "runtime_file_mappings": {
                    "schema": "BLIVE1_CAPTURE_PROCESS_MAPPINGS_V1",
                    "after_backend_open": runtime_after_open,
                    "after_backend_close": runtime_after_close,
                    "after_backend_open_sha256": digest(runtime_after_open),
                    "after_backend_close_sha256": digest(runtime_after_close),
                    "file_set_changed": (
                        digest(runtime_after_open["files"])
                        != digest(runtime_after_close["files"])
                    ),
                    "in_memory_code_verified": False,
                    "assessment": "ON_DISK_MAPPING_IDENTITIES_ONLY",
                },
                "capture_bytes": total_bytes, "clock_uncertainty_units": "nanoseconds",
                "scope_filter": FILTER, "packet_queue_capacity": QUEUE_SIZE}
    event_hash = hashlib.sha256(event_bytes).hexdigest()
    metadata["approved_source_sha256"] = options.get("source_sha256")
    metadata["approved_executable_sha256"] = options.get("executable_sha256")
    metadata["approved_library_sha256"] = options.get("library_sha256")
    metadata["code_sha256"] = {
        "runner": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "backend": hashlib.sha256(Path(__file__).with_name("blive1_pcap.py").read_bytes()).hexdigest(),
        "python_executable": hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest(),
    }
    seal = {
        "schema": "BLIVE1_CANDIDATE_SEAL_V3",
        "candidate_event_sha256": event_hash,
        "receipt_sha256": hashlib.sha256(canonical_bytes(legacy)).hexdigest(),
        "instrumentation_sha256": hashlib.sha256(canonical_bytes(metadata)).hexdigest(),
        "receipt": legacy,
        "instrumentation": metadata,
    }
    _write_file(output, "events.jsonl", event_bytes)
    seal_bytes = canonical_bytes(seal) + b"\n"
    _write_file(output, "candidate-seal.json", seal_bytes)
    marker = {
        "schema": "BLIVE1_CANDIDATE_FINAL_V1",
        "event_sha256": hashlib.sha256(event_bytes).hexdigest(),
        "candidate_seal_sha256": hashlib.sha256(seal_bytes).hexdigest(),
    }
    # Final marker is published only after both evidence files are synced.
    _write_file(output, "finalized.json", canonical_bytes(marker) + b"\n")


def _child(options, sender, parent_pid):
    try:
        # Linux kills the child on supervisor death, including a supervisor SIGKILL.
        libc = ctypes.CDLL(None, use_errno=True)
        if libc.prctl(1, signal.SIGKILL, 0, 0, 0) != 0 or os.getppid() != parent_pid:
            raise RuntimeError("cannot establish supervisor death handling")
        signal.alarm(options["duration"] + 4)
        _capture(options)
        sender.send(("OK", None))
    except BaseException as exc:
        sender.send(("FAILED", f"{type(exc).__name__}: {exc}"))
    finally:
        sender.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorize-r2-capture", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--duration", type=int, required=True)
    parser.add_argument("--host-inode", type=int, required=True)
    parser.add_argument("--host-fd", type=int, required=True)
    parser.add_argument("--library-fd", type=int, required=True)
    parser.add_argument("--library-sha256", required=True)
    parser.add_argument("--executable-sha256", required=True)
    parser.add_argument("--observer-inode", type=int, required=True)
    parser.add_argument("--ifindex", type=int, required=True)
    parser.add_argument("--bridge-ifindex", type=int, required=True)
    parser.add_argument("--peer-ifindex", type=int, required=True)
    parser.add_argument("--boot-id", required=True)
    parser.add_argument("--binding-sha256", required=True)
    parser.add_argument("--bindings", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--segment-id", required=True)
    args = parser.parse_args(argv)
    if (not args.authorize_r2_capture or not 1 <= args.duration <= 60
            or not args.output.is_absolute() or not re.fullmatch(r"[0-9a-f]{64}", args.binding_sha256)
            or not re.fullmatch(r"[0-9a-f]{40}", args.commit)
            or not re.fullmatch(r"[0-9a-f]{64}", args.library_sha256)
            or not re.fullmatch(r"[0-9a-f]{64}", args.executable_sha256)
            or min(args.host_fd, args.library_fd) < 0
            or min(args.host_inode, args.observer_inode, args.ifindex, args.bridge_ifindex, args.peer_ifindex) < 1):
        parser.error("missing authorization or invalid capture parameters")
    try:
        verify_host_anchor(args.host_fd, args.host_inode, args.observer_inode)
        source_root = Path(__file__).resolve().parents[3]
        args.source_sha256 = verify_committed_files(source_root, args.commit, SOURCE_PATHS)
        executable_fd = os.open("/proc/self/exe", os.O_RDONLY | os.O_CLOEXEC)
        try:
            verify_executable(executable_fd, args.executable_sha256)
        finally:
            os.close(executable_fd)
        verify_executable(args.library_fd, args.library_sha256)
    except (OSError, ValueError) as exc:
        parser.error(f"capture identity verification failed: {exc}")
    # The operator must provide a new output directory. Existing evidence is never opened.
    home = Path.home().resolve(strict=True)
    if (args.output.parent != home or not args.output.name.startswith("HN-AISS-BLIVE1-")
            or len(args.output.name) <= len("HN-AISS-BLIVE1-")):
        parser.error("output must be a new HN-AISS-BLIVE1-* directory directly under the home directory")
    if (not args.bindings.is_absolute() or args.bindings.parent != home
            or not args.bindings.name.startswith("HN-AISS-BLIVE1-BINDING-")
            or args.bindings.is_symlink() or not args.bindings.is_file()):
        parser.error("bindings must be a regular HN-AISS-BLIVE1-BINDING-* file under home")
    try:
        fd = os.open(args.bindings, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        with os.fdopen(fd, "rb") as binding_file:
            file_stat = os.fstat(binding_file.fileno())
            if (not stat.S_ISREG(file_stat.st_mode) or file_stat.st_uid != os.getuid()
                    or file_stat.st_nlink != 1 or file_stat.st_size > 8192):
                raise ValueError("binding file identity or size is invalid")
            binding_bytes = binding_file.read(8193)
    except (OSError, ValueError):
        parser.error("unable to verify binding file identity")
    if len(binding_bytes) > 8192:
        parser.error("binding file exceeds limit")
    try:
        raw_bindings = json.loads(binding_bytes)
        bindings = [asdict(Binding(**item)) for item in raw_bindings]
        if (len(bindings) != 2 or {item["ip"] for item in bindings} != ENDPOINTS
                or len({item["mac"] for item in bindings}) != 2
                or digest(bindings) != args.binding_sha256):
            raise ValueError("binding does not match approved endpoint pair")
    except (ValueError, TypeError, KeyError):
        parser.error("invalid or mismatched device binding")
    args.bindings = bindings
    args.output.mkdir(mode=0o700, exist_ok=False)
    context = multiprocessing.get_context("fork")
    receiving, sending = context.Pipe(duplex=False)
    process = context.Process(target=_child, args=(vars(args), sending, os.getpid()), daemon=False)
    process.start()
    sending.close()
    process.join(args.duration + 5)
    if process.is_alive():
        process.terminate()
        process.join(2)
        if process.is_alive():
            process.kill()
            process.join()
        print("FAILED: capture exceeded independent process deadline")
        return 1
    if not receiving.poll():
        print("FAILED: capture ended without final status")
        return 1
    status, detail = receiving.recv()
    print(status if detail is None else f"{status}: {detail}")
    return 0 if status == "OK" and process.exitcode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
