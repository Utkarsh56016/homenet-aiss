"""Independent feature-only replay fixture and transactional CLI smoke tests."""

from dataclasses import asdict, replace
from hashlib import sha256
import json
from pathlib import Path
from struct import pack
from subprocess import check_output

import pytest

from homenet_aiss.lab_live.b1_cli import main
from homenet_aiss.lab_live.b1_contract import Binding, Receipt
from homenet_aiss.lab_live.b1_store import FeatureStore


_NS = 1_000_000_000
_COMMIT = check_output(["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parents[1], text=True).strip()
_HEADER = pack("<IHHIIII", 0xA1B23C4D, 2, 4, 0, 0, 65535, 1)
_FRAME = bytes.fromhex(
    "020000000002 020000000001 0800 "
    "4500 001c 0000 4000 4001 0000 c0000201 c0000202 "
    "0800 0000 0000 0000"
)


def _write_json(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def _record(seconds, fraction, frame):
    return pack("<IIII", seconds, fraction, len(frame), len(frame)) + frame


@pytest.fixture
def fixture(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    coverage_evidence = source / "attestation.txt"
    coverage_evidence.write_bytes(b"TEST_ONLY synthetic reference coverage. No kernel capture occurred.\n")
    binding_file = source / "bindings.json"
    _write_json(binding_file, [asdict(Binding(device, "test-topology", mac, ip, 0, 20 * _NS))
                               for device, mac, ip in (
                                   ("a", "02:00:00:00:00:01", "192.0.2.1"),
                                   ("b", "02:00:00:00:00:02", "192.0.2.2"),
                               )])
    store = tmp_path / "derived"
    return source, coverage_evidence, binding_file, store


def _inputs(fixture, idx=0, **receipt_changes):
    source, coverage_evidence, _, _ = fixture
    pcap_path, receipt_path = source / f"input-{idx}.pcap", source / f"receipt-{idx}.json"
    reverse = (_FRAME[6:12] + _FRAME[0:6] + _FRAME[12:26] + _FRAME[30:34] + _FRAME[26:30]
               + _FRAME[34:] + b"pad!")
    raw = (_HEADER + _record(4, _NS - 1, _FRAME) + _record(5, 0, reverse)
           + _record(5, 0, _FRAME)) if idx == 0 else _HEADER + _record(16, 0, _FRAME)
    pcap_path.write_bytes(raw)
    receipt = Receipt(
        "PCAP_REPLAY", "test-run", "test-stream", f"test-segment-{idx}",
        sha256(raw).hexdigest(), "2" * 64, "test-topology", idx * 15 * _NS, (15 if idx == 0 else 20) * _NS,
        0, 2 if idx == 0 else 0, "PCAP_RECORD", 1, 1, 65535,
        0, 0, 0, True, True, sha256(coverage_evidence.read_bytes()).hexdigest(),
    )
    receipt = replace(receipt, **receipt_changes)
    _write_json(receipt_path, asdict(receipt))
    return pcap_path, receipt_path, receipt


def _args(fixture, pcap_path, receipt_path, *, idx=0, predecessor=None, evidence=True):
    _, coverage_evidence, binding_file, store = fixture
    argv = [
        "--pcap", str(pcap_path), "--receipt", str(receipt_path),
        "--bindings", str(binding_file), "--store", str(store),
        "--segment-index", str(idx), "--code-commit", _COMMIT,
    ]
    if evidence:
        argv.extend(("--coverage-evidence", str(coverage_evidence)))
    if predecessor is not None:
        argv.extend(("--previous-sha256", predecessor))
    return argv


def test_cli_independent_golden_features_reopen_and_conflict(fixture, capsys):
    source, _, binding_file, store = fixture
    pcap_path, receipt_path, receipt = _inputs(fixture)
    original = {path: path.read_bytes() for path in source.iterdir()}
    argv = _args(fixture, pcap_path, receipt_path)
    assert main(argv) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["committed"] is True
    assert result["mode"] == "FEATURE_ONLY_REPLAY"
    assert result["coverage_status"] == "REPLAY_ATTESTATION_ONLY"
    assert result["live_source_qualification"] == "NOT_ESTABLISHED"
    assert result["record_counts"] == {"ELIGIBLE": 4, "EMPTY": 2}
    rows = FeatureStore(store).read_windows()
    features = {(row["device_id"], row["window_start_ns"]): (row["features"], row["vector_sha256"])
                for row in rows}
    expected = {
        ("a", 0): [1.0, 1.0, 42.0], ("b", 0): [1.0, 0.0, 42.0],
        ("a", 5 * _NS): [2.0, 0.5, 44.0], ("b", 5 * _NS): [2.0, 0.5, 44.0],
        ("a", 10 * _NS): None, ("b", 10 * _NS): None,
    }
    assert features == {key: (values, sha256(pack("<3d", *values)).hexdigest() if values else None)
                        for key, values in expected.items()}
    assert main(argv) == 0
    assert json.loads(capsys.readouterr().out)["committed"] is False
    assert FeatureStore(store).read_windows() == rows
    assert all(path.read_bytes() == content for path, content in original.items())

    bindings = json.loads(binding_file.read_text())
    bindings[0]["device_id"] = "a-other"
    _write_json(binding_file, bindings)
    assert main(argv) == 1
    assert capsys.readouterr().err
    assert FeatureStore(store).read_windows() == rows

    binding_file.write_bytes(original[binding_file])
    next_pcap, next_receipt, _ = _inputs(fixture, idx=1)
    assert main(_args(fixture, next_pcap, next_receipt, idx=1, predecessor="0" * 64)) == 1
    assert FeatureStore(store).read_windows() == rows
    assert main(_args(fixture, next_pcap, next_receipt, idx=1, predecessor=receipt.source_sha256)) == 0
    assert len(FeatureStore(store).read_windows()) == 8


@pytest.mark.parametrize("bad_input", ["digest", "bindings", "missing-evidence", "output-alias", "commit", "wrong-sha"])
def test_cli_refuses_invalid_input_before_creating_store(fixture, capsys, bad_input):
    source, coverage_evidence, binding_file, store = fixture
    pcap_path, receipt_path, _ = _inputs(fixture)
    argv = _args(fixture, pcap_path, receipt_path, evidence=bad_input != "missing-evidence")
    if bad_input == "digest":
        coverage_evidence.write_bytes(b"changed")
    if bad_input == "bindings":
        binding_file.write_text('[{"schema":"B1_BINDING_V1","schema":"B1_BINDING_V1"}, {}]')
    if bad_input == "output-alias":
        argv[argv.index("--store") + 1] = str(source / "derived")
    if bad_input == "commit":
        argv[argv.index("--code-commit") + 1] = "HEAD"
    if bad_input == "wrong-sha":
        argv[argv.index("--code-commit") + 1] = "0" * 40
    assert main(argv) == 1
    assert capsys.readouterr().err.startswith("B1 replay rejected:")
    assert not store.exists() and not (source / "derived").exists()


def test_cli_records_explicit_abstention_for_unqualified_coverage(fixture, capsys):
    _, _, _, store = fixture
    pcap_path, receipt_path, _ = _inputs(fixture, coverage_verified=False, kernel_drops=None, evidence_sha256=None)
    assert main(_args(fixture, pcap_path, receipt_path, evidence=False)) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["coverage_status"] == "UNQUALIFIED" and result["record_counts"] == {"INELIGIBLE": 6}
    assert all(row["features"] is None for row in FeatureStore(store).read_windows())
