"""Rootless adversarial tests of the production libpcap boundary."""
from dataclasses import replace

import pytest

from homenet_aiss.ingestion.monitor import FILTER, Scope
from homenet_aiss.lab_live import blive1_pcap as pcap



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


class FakeLibpcap:
    def __init__(self, fail=None):
        self.fail = fail
        self.closed = 0
        self.compiled_filter = None
        self.activated = False
        self.freed = 0

    def _result(self, operation):
        return -1 if self.fail == operation else 0

    def pcap_create(self, interface, error):
        assert interface == b"ha-o0"
        return 123

    def pcap_set_snaplen(self, handle, value):
        assert value == 65535
        return self._result("snaplen")

    def pcap_set_promisc(self, handle, value):
        assert value == 0
        return self._result("promisc")

    def pcap_set_timeout(self, handle, value):
        assert value == 100
        return self._result("timeout")

    def pcap_set_tstamp_type(self, handle, value):
        assert value == pcap.PCAP_TSTAMP_HOST
        return self._result("origin")

    def pcap_set_tstamp_precision(self, handle, value):
        assert value == pcap.PCAP_TSTAMP_PRECISION_NANO
        return self._result("precision")

    def pcap_activate(self, handle):
        self.activated = True
        return self._result("activate")

    def pcap_datalink(self, handle):
        return 0 if self.fail == "datalink" else pcap.DLT_EN10MB

    def pcap_get_tstamp_precision(self, handle):
        return 0 if self.fail == "precision_readback" else pcap.PCAP_TSTAMP_PRECISION_NANO

    def pcap_compile(self, handle, program, expression, optimize, mask):
        self.compiled_filter = expression
        return self._result("compile")

    def pcap_setfilter(self, handle, program):
        return self._result("filter")

    def pcap_freecode(self, program):
        self.freed += 1

    def pcap_setnonblock(self, handle, enabled, error):
        assert enabled == 1
        return self._result("nonblock")

    def pcap_get_selectable_fd(self, handle):
        return -1 if self.fail == "selectable" else 9

    def pcap_stats(self, handle, stats):
        return -1

    def pcap_close(self, handle):
        self.closed += 1

    def pcap_geterr(self, handle):
        return b"fake failure"


@pytest.fixture
def scope():
    return Scope(1, 2, 3, 4, 5, "test-boot")


@pytest.mark.parametrize("failure", [
    "snaplen", "promisc", "timeout", "origin", "precision", "activate",
    "datalink", "precision_readback", "compile", "filter", "nonblock", "selectable",
])
def test_backend_failure_closes_owned_handle(monkeypatch, scope, failure):
    backend = FakeLibpcap(failure)
    monkeypatch.setattr(pcap, "_libpcap", lambda: backend)
    monkeypatch.setattr(Scope, "verify", lambda self: None)
    source = pcap.RestrictedPcap(scope)
    with pytest.raises(RuntimeError):
        source.open()
    assert backend.closed == 1
    assert source.handle is None
    if failure == "filter":
        assert backend.freed == 1


def test_recreated_namespace_after_activation_closes_handle(monkeypatch, scope):
    backend = FakeLibpcap()
    checks = []
    def verify(self):
        checks.append(1)
        if len(checks) == 2:
            raise ValueError("namespace recreated")
    monkeypatch.setattr(Scope, "verify", verify)
    monkeypatch.setattr(pcap, "_libpcap", lambda: backend)
    source = pcap.RestrictedPcap(scope)
    with pytest.raises(ValueError, match="recreated"):
        source.open()
    assert backend.activated and backend.closed == 1


def test_fixed_filter_and_unknown_stats(monkeypatch, scope):
    backend = FakeLibpcap()
    monkeypatch.setattr(Scope, "verify", lambda self: None)
    monkeypatch.setattr(pcap, "_libpcap", lambda: backend)
    source = pcap.RestrictedPcap(scope)
    source.open()
    assert backend.compiled_filter == FILTER.encode()
    assert source.stats() == {"received": None, "kernel_drops": None, "interface_drops": None}
    source.close()
    source.close()
    assert backend.closed == 1


def test_scope_check_precedes_loading_backend(monkeypatch, scope):
    monkeypatch.setattr(Scope, "verify", lambda self: (_ for _ in ()).throw(ValueError("scope")))
    def forbidden():
        pytest.fail("libpcap loaded before identity verification")
    monkeypatch.setattr(pcap, "_libpcap", forbidden)
    with pytest.raises(ValueError, match="scope"):
        pcap.RestrictedPcap(scope).open()


@pytest.mark.parametrize("timeout", [-1, 0.11, float("nan"), float("inf"), True])
def test_read_rejects_unbounded_timeout(monkeypatch, scope, timeout):
    backend = FakeLibpcap()
    monkeypatch.setattr(Scope, "verify", lambda self: None)
    monkeypatch.setattr(pcap, "_libpcap", lambda: backend)
    source = pcap.RestrictedPcap(scope)
    source.open()
    with pytest.raises(ValueError):
        source.read(timeout)
    source.close()


@pytest.mark.parametrize(("seconds", "nanoseconds", "caplen", "wirelen", "valid"), [
    (1_700_000_000, 123_456_789, 42, 42, True),
    (1_700_000_000, 1_000_000_000, 42, 42, False),
    (-1, 123, 42, 42, False),
    (1_700_000_000, 10, 43, 42, False),
    (1_700_000_000, 10, 65536, 65536, False),
])
def test_kernel_timestamp_and_frame_metadata_are_taken_from_pcap_header(
    monkeypatch, scope, seconds, nanoseconds, caplen, wirelen, valid
):
    import ctypes

    backend = FakeLibpcap()
    header = pcap._Header(pcap._Timeval(seconds, nanoseconds), caplen, wirelen)
    data = (ctypes.c_ubyte * 42)(*range(42))

    def next_packet(handle, header_out, data_out):
        ctypes.cast(header_out, ctypes.POINTER(ctypes.POINTER(pcap._Header)))[0] = ctypes.pointer(header)
        ctypes.cast(data_out, ctypes.POINTER(ctypes.POINTER(ctypes.c_ubyte)))[0] = ctypes.cast(
            data, ctypes.POINTER(ctypes.c_ubyte)
        )
        return 1

    class ReadySelector:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def register(self, fd, events):
            assert fd == 9

        def select(self, timeout):
            return [(object(), 1)]

    backend.pcap_next_ex = next_packet
    monkeypatch.setattr(Scope, "verify", lambda self: None)
    monkeypatch.setattr(pcap, "_libpcap", lambda: backend)
    monkeypatch.setattr(pcap.selectors, "DefaultSelector", ReadySelector)
    source = pcap.RestrictedPcap(scope)
    source.open()
    if valid:
        packet = source.read(0.01)
        assert packet.event_time_ns == seconds * 1_000_000_000 + nanoseconds
        assert packet.data == bytes(data)
        assert packet.captured_length == packet.original_length == 42
    else:
        with pytest.raises(ValueError):
            source.read(0.01)
    source.close()


def test_already_buffered_packet_is_read_when_fd_is_not_ready(monkeypatch, scope):
    import ctypes

    backend = FakeLibpcap()
    header = pcap._Header(pcap._Timeval(1_700_000_000, 100), 42, 42)
    data = (ctypes.c_ubyte * 42)(*range(42))

    def next_packet(handle, header_out, data_out):
        ctypes.cast(header_out, ctypes.POINTER(ctypes.POINTER(pcap._Header)))[0] = ctypes.pointer(header)
        ctypes.cast(data_out, ctypes.POINTER(ctypes.POINTER(ctypes.c_ubyte)))[0] = ctypes.cast(
            data, ctypes.POINTER(ctypes.c_ubyte)
        )
        return 1

    class NotReadySelector:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def register(self, fd, events):
            pass

        def select(self, timeout):
            return []

    backend.pcap_next_ex = next_packet
    monkeypatch.setattr(Scope, "verify", lambda self: None)
    monkeypatch.setattr(pcap, "_libpcap", lambda: backend)
    monkeypatch.setattr(pcap.selectors, "DefaultSelector", NotReadySelector)
    source = pcap.RestrictedPcap(scope)
    source.open()
    packet = source.read(0.01)
    assert packet is not None
    assert packet.event_time_ns == 1_700_000_000_000_000_100
    source.close()


@pytest.mark.parametrize(("utc", "boot"), [
    (50_000_000, 1_000),
    (1_000, 50_000_000),
    (-50_000_000, 1_000),
])
def test_runner_rejects_clock_steps_and_suspend(utc, boot):
    from homenet_aiss.lab_live.blive1_run import _clock_ok

    previous = {"utc_ns": 1_000_000_000, "monotonic_ns": 0,
                "boottime_ns": 0, "uncertainty_ns": 10}
    current = {"utc_ns": 1_000_000_000 + utc, "monotonic_ns": 1_000,
               "boottime_ns": boot, "uncertainty_ns": 10}
    with pytest.raises(ValueError, match="clock jump or suspend"):
        _clock_ok(previous, current)


def test_runner_rejects_foreign_endpoint():
    from scapy.layers.inet import ICMP, IP
    from scapy.layers.l2 import Ether
    from homenet_aiss.lab_live.blive1_run import _parse

    raw = bytes(Ether(src="02:00:00:00:00:01", dst="02:00:00:00:00:02")
                / IP(src="192.0.2.1", dst="10.250.42.20") / ICMP())
    packet = pcap.Packet(100, len(raw), len(raw), raw)
    with pytest.raises(ValueError, match="scope"):
        _parse(packet, 0, 0, [])


def test_atomic_output_never_replaces_an_existing_file(tmp_path):
    from homenet_aiss.lab_live.blive1_run import _write_file

    final = tmp_path / "events.jsonl"
    final.write_bytes(b"original")
    with pytest.raises(FileExistsError):
        _write_file(tmp_path, "events.jsonl", b"new")
    assert final.read_bytes() == b"original"


def test_atomic_output_link_failure_leaves_no_final(tmp_path, monkeypatch):
    import os
    from homenet_aiss.lab_live.blive1_run import _write_file

    def fail(*args):
        raise OSError("simulated disk failure")
    monkeypatch.setattr(os, "link", fail)
    with pytest.raises(OSError, match="disk failure"):
        _write_file(tmp_path, "receipt.json", b"receipt")
    assert not (tmp_path / "receipt.json").exists()
    assert (tmp_path / "receipt.json.partial").read_bytes() == b"receipt"


def test_cli_refuses_capture_without_explicit_authorization(tmp_path, monkeypatch):
    from pathlib import Path
    from homenet_aiss.lab_live import blive1_run as runner

    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    def forbidden(*args, **kwargs):
        pytest.fail("started process before authorization")
    monkeypatch.setattr(runner.multiprocessing, "Process", forbidden)
    output = tmp_path / "HN-AISS-BLIVE1-unapproved"
    arguments = [
        "--output", str(output), "--duration", "10",
        "--host-inode", "1", "--observer-inode", "2",
        "--ifindex", "3", "--bridge-ifindex", "4", "--peer-ifindex", "5",
        "--boot-id", "test-boot", "--binding-sha256", "a" * 64,
        "--bindings", str(tmp_path / "HN-AISS-BLIVE1-BINDING-test"),
        "--commit", "b" * 40, "--segment-id", "test",
    ]
    with pytest.raises(SystemExit) as raised:
        runner.main(arguments)
    assert raised.value.code == 2
    assert not output.exists()


def test_host_identity_mismatch_fails_before_scope_check(monkeypatch, scope):
    from types import SimpleNamespace
    from homenet_aiss.lab_live import blive1_run as runner

    monkeypatch.setattr(runner.os, "stat", lambda path: SimpleNamespace(st_ino=999))

    def forbidden(self):
        pytest.fail("scope checked with mismatched host identity")
    monkeypatch.setattr(Scope, "check_identity", forbidden)
    with pytest.raises(ValueError, match="PID 1"):
        runner._host_check(scope)


def test_synthetic_acquisition_is_refused_by_fixture_only_oracle(tmp_path, monkeypatch):
    import json
    import struct
    from dataclasses import asdict
    from hashlib import sha256
    from scapy.layers.inet import ICMP, IP
    from scapy.layers.l2 import Ether

    from homenet_aiss.lab_live import blive1_run as runner
    from homenet_aiss.lab_live.b1_contract import Binding, digest
    from homenet_aiss.lab_live.blive1_provenance import REFERENCE_SCHEMA_V2, qualify_sealed

    bindings = [
        Binding("sender", "test", "02:00:00:00:00:01", "10.250.42.10", 0, 20_000_000_000),
        Binding("receiver", "test", "02:00:00:00:00:02", "10.250.42.20", 0, 20_000_000_000),
    ]
    raw = bytes(Ether(src=bindings[0].mac, dst=bindings[1].mac)
                / IP(src=bindings[0].ip, dst=bindings[1].ip) / ICMP())
    packet = pcap.Packet(6_000_000_000, len(raw), len(raw), raw)

    class FakeSource:
        def __init__(self, scope):
            self.packets = [packet]

        def open(self):
            pass

        def read(self, timeout):
            return self.packets.pop(0) if self.packets else None

        def stats(self):
            return {"received": 1, "kernel_drops": 0, "interface_drops": None}

        def close(self):
            pass

    times = iter((0, 1_000_000_000, 1_000_000_100, 5_000_000_000, 5_000_000_001))
    def clock():
        mono = next(times)
        return {"utc_ns": 5_000_000_000 + mono, "monotonic_ns": mono,
                "boottime_ns": mono, "uncertainty_ns": 0}

    monkeypatch.setattr(runner, "_host_check", lambda scope: None)
    monkeypatch.setattr(runner, "RestrictedPcap", FakeSource)
    monkeypatch.setattr(
        runner, "current_process_snapshot", _fixture_runtime_snapshot
    )
    monkeypatch.setattr(runner, "clock_sample", clock)
    options = {"host_inode": 1, "observer_inode": 2, "ifindex": 3, "bridge_ifindex": 4,
               "peer_ifindex": 5, "boot_id": "test-boot", "duration": 5, "output": str(tmp_path),
               "binding_sha256": digest([asdict(x) for x in bindings]),
               "bindings": [asdict(x) for x in bindings], "segment_id": "candidate", "commit": "a" * 40}
    runner._capture(options)
    events = (tmp_path / "events.jsonl").read_bytes()
    seal = json.loads((tmp_path / "candidate-seal.json").read_bytes())
    reference_pcap = struct.pack("<IHHIIII", 0xA1B23C4D, 2, 4, 0, 0, 65535, 1)
    reference_pcap += struct.pack("<IIII", 6, 0, len(raw), len(raw)) + raw
    receipt = json.loads(json.dumps(seal["receipt"]))
    receipt["segment_id"] = "reference"
    receipt["scope"]["backend"] = "independent-reference"
    reference = {"schema": REFERENCE_SCHEMA_V2, "reference_pcap_sha256": sha256(reference_pcap).hexdigest(),
                 "receipt_sha256": digest(receipt), "receipt": receipt}
    with pytest.raises(ValueError, match="TEST_ONLY"):
        qualify_sealed(events, seal, reference_pcap, reference, tuple(bindings))


def test_acquisition_failure_closes_source_and_leaves_no_receipt(tmp_path, monkeypatch):
    from homenet_aiss.lab_live import blive1_run as runner

    instances = []
    class CrashingSource:
        def __init__(self, scope):
            self.closed = False
            instances.append(self)

        def open(self):
            pass

        def read(self, timeout):
            raise OSError("injected backend crash")

        def close(self):
            self.closed = True

    now = iter((0, 1))
    def clock():
        value = next(now)
        return {"utc_ns": 5_000_000_000 + value, "monotonic_ns": value,
                "boottime_ns": value, "uncertainty_ns": 0}

    monkeypatch.setattr(runner, "_host_check", lambda scope: None)
    monkeypatch.setattr(runner, "RestrictedPcap", CrashingSource)
    monkeypatch.setattr(
        runner, "current_process_snapshot", _fixture_runtime_snapshot
    )
    monkeypatch.setattr(runner, "clock_sample", clock)
    options = {"host_inode": 1, "observer_inode": 2, "ifindex": 3,
               "bridge_ifindex": 4, "peer_ifindex": 5, "boot_id": "test-boot",
               "duration": 5, "output": str(tmp_path)}
    with pytest.raises(OSError, match="backend crash"):
        runner._capture(options)
    assert instances[0].closed
    assert not (tmp_path / "candidate-seal.json").exists()
    assert not (tmp_path / "events.jsonl").exists()


def test_worker_refuses_start_when_supervisor_died(monkeypatch):
    from homenet_aiss.lab_live import blive1_run as runner

    class Libc:
        def prctl(self, *args):
            return 0

    class Sender:
        def __init__(self):
            self.messages = []
            self.closed = False

        def send(self, value):
            self.messages.append(value)

        def close(self):
            self.closed = True

    def forbidden(options):
        pytest.fail("capture started after supervisor death")
    monkeypatch.setattr(runner.ctypes, "CDLL", lambda *args, **kwargs: Libc())
    monkeypatch.setattr(runner.os, "getppid", lambda: 42)
    monkeypatch.setattr(runner, "_capture", forbidden)
    sender = Sender()
    runner._child({"duration": 5}, sender, parent_pid=123)
    assert sender.closed
    assert sender.messages[0][0] == "FAILED"
    assert "supervisor death" in sender.messages[0][1]
