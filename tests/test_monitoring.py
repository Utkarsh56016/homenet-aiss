"""Rootless supervisor acceptance against B5 with a fake Scapy capture driver."""
from dataclasses import dataclass
import fcntl
import json
import multiprocessing
import time
from types import SimpleNamespace

import pytest
from scapy.layers.inet import ICMP, IP
from scapy.layers.l2 import Ether
from scapy import sendrecv

from homenet_aiss.ingestion import monitor
from homenet_aiss.service.live_observer import snapshot, supervisor_snapshot

COMMIT = "a" * 40


@dataclass(frozen=True)
class VerifiedScope:
    approved: bool = True

    def verify(self):
        if not self.approved:
            raise ValueError("out of scope")

    check_identity = verify


class FakeCapture:
    def __init__(self, iface, filter, prn, store, started_callback):
        assert iface == monitor.INTERFACE and filter == monitor.FILTER and store is False
        self.prn = prn
        self.ready = started_callback
        self.thread = None

    def start(self):
        self.prn(Ether(src="02:00:00:00:00:01", dst="02:00:00:00:00:02")
                 / IP(src="10.250.42.10", dst="10.250.42.20") / ICMP())
        self.ready()

    def stop(self):
        pass


@pytest.fixture
def spool(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    root = tmp_path / "monitor"
    root.mkdir(mode=0o700)
    monkeypatch.setattr(sendrecv, "AsyncSniffer", FakeCapture)
    return root


def receipts(spool):
    return [monitor.read_metadata(path) for path in (spool / "sessions").glob("*/receipt.json")]


def test_rotation_restart_and_retention(spool, monkeypatch):
    monkeypatch.setattr(monitor, "ROTATE_BYTES", 512)
    assert monitor.Supervisor(spool, VerifiedScope(), COMMIT, seconds=5, retain=3).run(limit=2) == 0
    before = {path: path.read_bytes() for path in spool.glob("sessions/*/capture.jsonl")}
    assert len(before) == 2
    for path, raw in before.items():
        lines = [json.loads(line) for line in raw.splitlines()]
        assert lines[0]["event_type"] == "SESSION_START"
        assert lines[-1]["event_type"] == "SESSION_STOP"
        assert sum(row["event_type"] == "SESSION_STOP" for row in lines) == 1
        assert {row["capture_session_id"] for row in lines} == {path.parent.name}
        assert lines[-1]["data"]["observed_packet_count"] == 1
        assert path.stat().st_mode & 0o222 == 0
    assert all(result["reason"] == "SIZE_ROTATION" for result in receipts(spool))
    assert monitor.Supervisor(spool, VerifiedScope(), COMMIT, seconds=5, retain=3).run() == 1
    assert all(path.read_bytes() == raw for path, raw in before.items())
    assert len(receipts(spool)) == 3
    health, path = supervisor_snapshot(str(spool))
    assert path is None and health["status"] == "FAILED" and health["reason"] == "RETENTION_LIMIT"
    assert health["completed_sessions"] == 3


def test_interrupted_capture_is_preserved_on_restart(spool):
    assert monitor.Supervisor(spool, VerifiedScope(), COMMIT, seconds=.15).run(limit=1) == 0
    incomplete = spool / "sessions" / ("HN-AISS-MON-" + "f" * 32)
    incomplete.mkdir(mode=0o700)
    raw = b'{"interrupted":'
    (incomplete / "capture.jsonl").write_bytes(raw)
    assert monitor.Supervisor(spool, VerifiedScope(), COMMIT, seconds=.15).run(limit=1) == 0
    recovered = monitor.read_metadata(incomplete / "receipt.json")
    assert recovered["outcome"] == "FAILED"
    assert recovered["transitions"][0]["state"] == "RECOVERING"
    assert (incomplete / "capture.jsonl").read_bytes() == raw
    health, source = supervisor_snapshot(str(spool))
    assert health["failed_sessions"] == 1 and health["completed_sessions"] == 2
    data = snapshot(str(source), "capture.jsonl")
    assert data["status"] == "STOPPED" and data["packet_count"] == 1


def test_supervisor_sigkill_releases_capture_lease_and_recovers(spool):
    supervisor = monitor.Supervisor(spool, VerifiedScope(), COMMIT, seconds=60)
    controller = multiprocessing.get_context("fork").Process(target=supervisor.run)
    controller.start()
    try:
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            health, source = supervisor_snapshot(str(spool))
            if health["status"] == "RUNNING" and source is not None:
                break
            time.sleep(.05)
        else:
            pytest.fail("supervisor never published ready")
    finally:
        controller.kill()
        controller.join(5)
    path = source / "capture.jsonl"
    original = path.read_bytes()
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        try:
            assert monitor.Supervisor(spool, VerifiedScope(), COMMIT, seconds=60).run(limit=0) == 1
            break
        except BlockingIOError:
            time.sleep(.05)
    else:
        pytest.fail("orphan collector retained the spool lock")
    receipt = monitor.read_metadata(source / "receipt.json")
    assert receipt["reason"] == "PREVIOUS_SESSION_INTERRUPTED"
    assert path.read_bytes() == original and b'"SESSION_STOP"' not in original


def failing_worker(*args):
    raise RuntimeError("rootless injected child failure")


def test_persistent_restart_budget(spool):
    for count in range(3):
        supervisor = monitor.Supervisor(spool, VerifiedScope(), COMMIT, worker=failing_worker)
        assert supervisor.run(limit=1) == 1
        assert len(receipts(spool)) == count + 1
    assert monitor.Supervisor(spool, VerifiedScope(), COMMIT).run(limit=1) == 1
    assert len(receipts(spool)) == 3
    assert supervisor_snapshot(str(spool))[0]["reason"] == "RESTART_BUDGET_EXHAUSTED"


def test_wrong_namespace_and_disk_reserve_prevent_launch(spool, monkeypatch):
    with pytest.raises(ValueError, match="out of scope"):
        monitor.Supervisor(spool, VerifiedScope(False), COMMIT).run(limit=1)
    assert not list((spool / "sessions").iterdir())
    assert supervisor_snapshot(str(spool))[0]["reason"] == "SCOPE_VALIDATION_FAILED"
    monkeypatch.setattr(monitor.shutil, "disk_usage", lambda path: SimpleNamespace(free=0))
    assert monitor.Supervisor(spool, VerifiedScope(False), COMMIT).run(limit=1) == 1
    assert supervisor_snapshot(str(spool))[0]["reason"] == "DISK_RESERVE"
    assert not list((spool / "sessions").iterdir())


def test_scope_rejects_launch_namespace_and_recreated_interface(monkeypatch):
    scope = monitor.Scope(100, 300, 21, 22, 23, "approved-boot")
    monkeypatch.setattr(monitor, "BOOT_ID", SimpleNamespace(read_text=lambda: "other-boot\n"))
    with pytest.raises(ValueError, match="another boot"):
        scope.check_identity()
    monkeypatch.setattr(monitor, "BOOT_ID", SimpleNamespace(read_text=lambda: "approved-boot\n"))
    monkeypatch.setattr(monitor, "NAMESPACE", SimpleNamespace(
        lstat=lambda: SimpleNamespace(st_uid=0, st_ino=300, st_mode=0o100444)))
    with monkeypatch.context() as scoped:
        scoped.setattr(monitor.os, "stat", lambda *args: SimpleNamespace(st_ino=100))
        with pytest.raises(ValueError, match="namespace identity"):
            scope.check_identity()
        scoped.setattr(monitor.os, "stat", lambda *args: SimpleNamespace(st_ino=300))
        scoped.setattr(monitor.socket, "if_nametoindex", lambda name: 901)
        with pytest.raises(ValueError, match="interface identity"):
            scope.check_identity()


def test_topology_rejects_extra_interface_and_default_route(monkeypatch):
    scope = monitor.Scope(100, 300, 21, 22, 23, "approved-boot")
    monkeypatch.setattr(monitor.Scope, "check_identity", lambda self: None)
    links = [{"ifname": "lo"}, {"ifname": "br-ha0", "flags": ["UP"], "linkinfo": {"info_kind": "bridge"}}]
    links.extend({"ifname": name, "master": "br-ha0", "flags": ["LOWER_UP"],
                  "link_netnsid": peer, "linkinfo": {"info_kind": "veth"}}
                 for peer, name in enumerate(("ha-o0", "ha-o1")))
    routes = [{"dst": "127.0.0.0/8", "dev": "lo"}]
    outputs = {("-d", "link", "show"): links, ("addr", "show"): [],
               ("-4", "route", "show", "table", "all"): routes,
               ("-6", "route", "show", "table", "all"): []}

    def command(argv, **kwargs):
        assert argv[:2] == [monitor.IP, "-j"]
        return SimpleNamespace(stdout=json.dumps(outputs[tuple(argv[2:])]))

    monkeypatch.setattr(monitor.subprocess, "run", command)
    scope.verify()
    links.append({"ifname": "wlan0"})
    with pytest.raises(ValueError, match="interface inventory"):
        scope.verify()
    links.pop()
    routes.append({"dst": "default", "dev": "br-ha0"})
    with pytest.raises(ValueError, match="unexpected route"):
        scope.verify()


def test_stale_health_and_read_only_api(spool, monkeypatch, tmp_path):
    from fastapi.testclient import TestClient
    from homenet_aiss.service.api import create_app
    from homenet_aiss.service.config import ApplicationConfig
    from homenet_aiss.service.decision_service import DecisionService

    supervisor = monitor.Supervisor(spool, VerifiedScope(), COMMIT)
    monkeypatch.setattr(monitor, "get_utc_timestamp_iso", lambda: "2020-01-01T00:00:00+00:00")
    supervisor.publish("RUNNING", "B5_READY")
    monkeypatch.setenv("HOMENET_AISS_MONITOR_ROOT", str(spool))
    client = TestClient(create_app(DecisionService(config=ApplicationConfig(
        runtime_dir=tmp_path, db_path=tmp_path / "offline.sqlite3"))))
    metrics = client.get("/v1/lab/monitoring").json()
    assert metrics["state"] == "RUNNING" and metrics["status"] == "STALE"
    assert client.get("/v1/lab/observation").json()["status"] == "STALE"
    assert client.post("/v1/lab/monitoring").status_code == 405
    assert client.get("/v1/lab/enforcement").json()["production"]["authorization"] == "NOT_AUTHORIZED"
    assert client.get("/v1/events").json()["total_count"] == 0
    assert "lab-monitor-health" in client.get("/").text


def test_existing_evidence_is_not_claimed_as_spool(spool):
    original = spool / "SHA256SUMS"
    original.write_text("old evidence\n")
    with pytest.raises(ValueError, match="dedicated spool"):
        monitor.Supervisor(spool, VerifiedScope(), COMMIT).run()
    assert list(spool.iterdir()) == [original]


def test_seal_rejects_footer_count_mismatch(spool):
    assert monitor.Supervisor(spool, VerifiedScope(), COMMIT, seconds=.15).run(limit=1) == 0
    original = next(spool.glob("sessions/*/capture.jsonl"))
    rows = [json.loads(line) for line in original.read_text().splitlines()]
    rows[-1]["data"]["observed_packet_count"] += 1
    corrupt = spool / "corrupt.jsonl"
    corrupt.write_text("".join(json.dumps(row) + "\n" for row in rows))
    with pytest.raises(ValueError, match="footer count"):
        monitor.seal(corrupt, original.parent.name, COMMIT)


def test_second_supervisor_cannot_write_while_lock_is_held(spool):
    with (spool / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(BlockingIOError):
            monitor.Supervisor(spool, VerifiedScope(), COMMIT).run(limit=1)
    assert not (spool / "state.json").exists()
