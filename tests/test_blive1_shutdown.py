"""Rootless tests for bounded shutdown and conservative completeness."""
from dataclasses import asdict
import json

import pytest
from scapy.layers.inet import ICMP, IP
from scapy.layers.l2 import Ether

from homenet_aiss.lab_live import blive1_run as runner
from homenet_aiss.lab_live.b1_contract import Binding, digest
from homenet_aiss.lab_live.blive1_pcap import Packet



def _fixture_runtime_snapshot():
    """Synthetic provenance for tests using a fake capture backend."""
    return {
        "schema": "BLIVE1_FILE_MAPPING_INVENTORY_V1",
        "status": "TEST_ONLY_INJECTED",
        "files": [{
            "path": "synthetic://capture-backend",
            "sha256": "f" * 64,
        }],
        "in_memory_code_verified": False,
        "python_imports_verified": False,
        "skipped_nonfile_executable_mappings": 0,
    }


BINDINGS = [
    Binding("sender", "test", "02:00:00:00:00:01", "10.250.42.10", 0, 20_000_000_000),
    Binding("receiver", "test", "02:00:00:00:00:02", "10.250.42.20", 0, 20_000_000_000),
]
RAW = bytes(Ether(src=BINDINGS[0].mac, dst=BINDINGS[1].mac)
            / IP(src=BINDINGS[0].ip, dst=BINDINGS[1].ip) / ICMP())


def options(path):
    rows = [asdict(item) for item in BINDINGS]
    return {"host_inode": 1, "observer_inode": 2, "ifindex": 3, "bridge_ifindex": 4,
            "peer_ifindex": 5, "boot_id": "test-boot", "duration": 5, "output": str(path),
            "binding_sha256": digest(rows), "bindings": rows,
            "segment_id": "candidate", "commit": "a" * 40}


def prepare(monkeypatch, source):
    class Source:
        def __init__(self, scope):
            pass

        def open(self):
            source["opened"] = True

        def read(self, timeout):
            source["timeouts"].append(timeout)
            value = source["records"].pop(0) if source["records"] else None
            if isinstance(value, BaseException):
                raise value
            return value

        def stats(self):
            return {"received": source.get("received"), "kernel_drops": source.get("drops"),
                    "interface_drops": None}

        def close(self):
            source["closed"] = True

    times = iter((0, 5_000_000_000, 5_000_000_001))
    def clock():
        value = next(times)
        return {"utc_ns": 5_000_000_000 + value, "monotonic_ns": value,
                "boottime_ns": value, "uncertainty_ns": 0}
    monkeypatch.setattr(runner, "_host_check", lambda scope: None)
    monkeypatch.setattr(runner, "RestrictedPcap", Source)
    monkeypatch.setattr(
        runner, "current_process_snapshot", _fixture_runtime_snapshot
    )
    monkeypatch.setattr(runner, "clock_sample", clock)


def test_drain_preserves_pre_stop_frames_and_marks_uncertain(tmp_path, monkeypatch):
    buffered = Packet(6_000_000_000, len(RAW), len(RAW), RAW)
    late = Packet(11_000_000_000, len(RAW), len(RAW), RAW)
    source = {"records": [buffered, late, None], "timeouts": [], "drops": 0}
    prepare(monkeypatch, source)
    runner._capture(options(tmp_path))
    sealed = json.loads((tmp_path / "candidate-seal.json").read_bytes())
    metadata = sealed["instrumentation"]
    assert source["closed"]
    assert source["timeouts"] == [0, 0, 0]
    assert metadata["lifecycle"] == ["RUNNING", "STOP_REQUESTED", "BOUNDED_DRAIN", "CLOSED", "INCONCLUSIVE"]
    assert metadata["delivered_to_application"] == 2
    assert metadata["persisted_frame_count"] == 1
    assert metadata["late_packets_after_stop"] == 1
    assert metadata["application_queue_drops"] == 0
    assert metadata["buffered_or_unaccounted_at_shutdown"] == "UNKNOWN"
    assert sealed["receipt"]["queue_drops"] == 0
    assert sealed["receipt"]["scope"]["timestamp_origin"] == "UNKNOWN"
    assert sealed["receipt"]["scope"]["resolution_ns"] == 1
    claims = metadata["timestamp_claims"]
    assert claims["type_requested"] == "PCAP_TSTAMP_HOST"
    assert claims["precision_requested_ns"] == 1
    assert claims["clock_origin_verified"] is False
    assert claims["utc_alignment_verified"] is False
    assert claims["timestamp_accuracy_ns"] is None
    mappings = metadata["runtime_file_mappings"]
    assert mappings["schema"] == "BLIVE1_CAPTURE_PROCESS_MAPPINGS_V1"
    assert mappings["after_backend_open"]["status"] == "TEST_ONLY_INJECTED"
    assert mappings["after_backend_close"]["status"] == "TEST_ONLY_INJECTED"
    assert mappings["after_backend_open_sha256"] == digest(mappings["after_backend_open"])
    assert mappings["after_backend_close_sha256"] == digest(mappings["after_backend_close"])
    assert mappings["in_memory_code_verified"] is False
    assert metadata["dependency_integrity"] == "UNKNOWN"


def test_empty_nonblocking_read_is_not_completion_proof(tmp_path, monkeypatch):
    source = {"records": [None], "timeouts": []}
    prepare(monkeypatch, source)
    runner._capture(options(tmp_path))
    metadata = json.loads((tmp_path / "candidate-seal.json").read_bytes())["instrumentation"]
    assert metadata["capture_completeness"] == "UNKNOWN"
    assert metadata["socket_stats"]["kernel_drops"] is None


def test_drain_failure_closes_without_final_receipt(tmp_path, monkeypatch):
    source = {"records": [OSError("drain failed")], "timeouts": []}
    prepare(monkeypatch, source)
    with pytest.raises(OSError, match="drain failed"):
        runner._capture(options(tmp_path))
    assert source["closed"]
    assert not (tmp_path / "candidate-seal.json").exists()


def test_exhausted_drain_budget_remains_unknown(tmp_path, monkeypatch):
    source = {"records": [None], "timeouts": []}
    prepare(monkeypatch, source)
    monkeypatch.setattr(runner, "DRAIN_LIMIT", 0)
    runner._capture(options(tmp_path))
    metadata = json.loads((tmp_path / "candidate-seal.json").read_bytes())["instrumentation"]
    assert metadata["drain_reads"] == 0
    assert metadata["capture_completeness"] == "UNKNOWN"


def test_worker_alarm_interrupts_stalled_backend(monkeypatch):
    import multiprocessing
    import os
    import signal
    import time

    def blocked(options):
        time.sleep(30)

    monkeypatch.setattr(runner, "_capture", blocked)
    ctx = multiprocessing.get_context("fork")
    receiver, sender = ctx.Pipe(duplex=False)
    worker = ctx.Process(target=runner._child,
                         args=({"duration": 0}, sender, os.getpid()))
    worker.start()
    sender.close()
    worker.join(7)
    if worker.is_alive():
        worker.kill()
        worker.join()
        pytest.fail("worker did not stop after its independent alarm")
    assert worker.exitcode == -signal.SIGALRM
    receiver.close()


def test_interrupted_finalization_leaves_no_final_marker(tmp_path, monkeypatch):
    source = {"records": [None], "timeouts": []}
    prepare(monkeypatch, source)
    real_write = runner._write_file

    def failing_write(directory, name, data):
        if name == "candidate-seal.json":
            raise OSError("injected finalization failure")
        return real_write(directory, name, data)

    monkeypatch.setattr(runner, "_write_file", failing_write)
    with pytest.raises(OSError, match="injected finalization failure"):
        runner._capture(options(tmp_path))
    assert source["closed"]
    assert (tmp_path / "events.jsonl").exists()
    assert not (tmp_path / "finalized.json").exists()


def test_supervised_fork_retains_operator_descriptors(monkeypatch):
    import multiprocessing
    import os

    read_fd, write_fd = os.pipe()
    try:
        def check_inherited(options):
            os.fstat(options["host_fd"])
            os.fstat(options["library_fd"])

        monkeypatch.setattr(runner, "_capture", check_inherited)
        ctx = multiprocessing.get_context("fork")
        receiver, sender = ctx.Pipe(duplex=False)
        worker = ctx.Process(target=runner._child,
                             args=({"duration": 1, "host_fd": read_fd,
                                    "library_fd": write_fd}, sender, os.getpid()))
        worker.start()
        sender.close()
        worker.join(5)
        if worker.is_alive():
            worker.kill()
            worker.join()
            pytest.fail("forked supervisor did not finish")
        assert worker.exitcode == 0
        assert receiver.recv() == ("OK", None)
        receiver.close()
    finally:
        os.close(read_fd)
        os.close(write_fd)


def test_runtime_inventory_failure_prevents_finalization(
    tmp_path, monkeypatch
):
    source = {"records": [None], "timeouts": []}
    prepare(monkeypatch, source)

    def rejected_inventory():
        raise ValueError("runtime mapping identity mismatch")

    monkeypatch.setattr(
        runner, "current_process_snapshot", rejected_inventory
    )

    with pytest.raises(ValueError, match="runtime mapping identity"):
        runner._capture(options(tmp_path))

    assert source["closed"]
    assert not (tmp_path / "events.jsonl").exists()
    assert not (tmp_path / "candidate-seal.json").exists()
    assert not (tmp_path / "finalized.json").exists()
