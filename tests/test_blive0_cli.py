"""Exercise the assembled rootless qualification CLI without a socket."""

from dataclasses import asdict, replace
from hashlib import sha256
import json
import struct

from homenet_aiss.lab_live.b1_contract import Binding, digest
from homenet_aiss.lab_live.blive0_cli import main
from homenet_aiss.lab_live.blive0_contract import ClockSample, Frame, Receipt, Scope


def test_fixture_cli_provenance_and_closed_gates(tmp_path, capsys):
    bindings = (
        Binding("a", "test-topology", "02:00:00:00:00:01", "192.0.2.1", 0, 10_000_000_000),
        Binding("b", "test-topology", "02:00:00:00:00:02", "192.0.2.2", 0, 10_000_000_000),
    )
    wire = bytes.fromhex(
        "020000000002 020000000001 0800 4500 001c 0000 4000 4001 0000 c0000201 c0000202 0800 0000 0000 0000"
    )
    pcap = struct.pack("<IHHIIII", 0xA1B23C4D, 2, 4, 0, 0, 65535, 1)
    pcap += struct.pack("<IIII", 6, 0, len(wire), len(wire)) + wire
    scope = Scope("test-boot", 1234, 17, "ha-o0", "test-kernel", "KERNEL_HOST_UTC", 1, 65535,
                  "a" * 64, digest([asdict(binding) for binding in bindings]))
    receipt = Receipt("test-segment", scope, sha256(pcap).hexdigest(), "a" * 40,
                      ClockSample(5_000_000_000, 1_000_000_000, 1_000_000_000),
                      ClockSample(10_000_000_000, 6_000_000_000, 6_000_000_000),
                      0, 0, 0, 1)
    frame = Frame(0, 6_000_000_000, 2_000_000_100, len(wire), len(wire),
                  bindings[0].mac, bindings[1].mac, bindings[0].ip, bindings[1].ip,
                  frame_sha256=sha256(wire).hexdigest())
    files = {
        "pcap": pcap,
        "frames": (json.dumps(asdict(frame)) + "\n").encode(),
        "receipt": json.dumps(asdict(receipt)).encode(),
        "reference-receipt": json.dumps(asdict(replace(
            receipt, segment_id="reference-segment", scope=replace(scope, backend="reference-kernel"),
        ))).encode(),
        "bindings": json.dumps([asdict(binding) for binding in bindings]).encode(),
    }
    argv = []
    for name, data in files.items():
        path = tmp_path / name
        path.write_bytes(data)
        argv.extend(("--" + name, str(path)))

    assert main(argv) == 0
    positive = json.loads(capsys.readouterr().out)
    assert positive["status"] == "FIXTURE_PASS"
    assert positive["live_source_qualification"] == "NOT_ESTABLISHED"
    assert positive["input_sha256"]["pcap"] == sha256(pcap).hexdigest()
    assert len(positive["harness_sha256"]["blive0_oracle.py"]) == 64
    assert all((tmp_path / name).read_bytes() == data for name, data in files.items())

    (tmp_path / "receipt").write_text(json.dumps(asdict(replace(receipt, purpose="OFFLINE_REVIEW"))))
    assert main(argv) == 1
    assert json.loads(capsys.readouterr().out)["live_source_qualification"] == "NOT_ESTABLISHED"

    (tmp_path / "frames").write_bytes(b'{"duplicate": 1, "duplicate": 2}\n')
    assert main(argv) == 1
    invalid = json.loads(capsys.readouterr().out)
    assert invalid["status"] == "INELIGIBLE"
    assert "duplicate JSON key" in invalid["detail"]
