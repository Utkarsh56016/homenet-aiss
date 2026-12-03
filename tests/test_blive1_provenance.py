from dataclasses import asdict, replace
from hashlib import sha256
import json
import struct

import pytest

from homenet_aiss.lab_live.b1_contract import Binding, digest
from homenet_aiss.lab_live.blive0_contract import ClockSample, Frame, Receipt, Scope
from homenet_aiss.lab_live.blive1_provenance import CANDIDATE_SCHEMA, REFERENCE_SCHEMA, CANDIDATE_SCHEMA_V2, REFERENCE_SCHEMA_V2, INSTRUMENTED_CANDIDATE_SCHEMA, qualify_sealed


def evidence():
    bindings = (
        Binding("a", "test-topology", "02:00:00:00:00:01", "192.0.2.1", 0, 10_000_000_000),
        Binding("b", "test-topology", "02:00:00:00:00:02", "192.0.2.2", 0, 10_000_000_000),
    )
    wire = bytes.fromhex("020000000002 020000000001 0800 4500 001c 0000 4000 4001 0000 c0000201 c0000202 0800 0000 0000 0000")
    pcap = struct.pack("<IHHIIII", 0xA1B23C4D, 2, 4, 0, 0, 65535, 1)
    pcap += struct.pack("<IIII", 6, 0, len(wire), len(wire)) + wire
    scope = Scope("test-boot", 1234, 17, "ha-o0", "candidate", "KERNEL_HOST_UTC", 1, 65535,
                  "a" * 64, digest([asdict(binding) for binding in bindings]))
    receipt = Receipt("candidate", scope, "0" * 64, "a" * 40,
                      ClockSample(5_000_000_000, 1_000_000_000, 1_000_000_000),
                      ClockSample(10_000_000_000, 6_000_000_000, 6_000_000_000), 0, 0, 0, 1)
    frame = Frame(0, 6_000_000_000, 2_000_000_100, len(wire), len(wire),
                  bindings[0].mac, bindings[1].mac, bindings[0].ip, bindings[1].ip,
                  frame_sha256=sha256(wire).hexdigest())
    events = (json.dumps(asdict(frame)) + "\n").encode()
    candidate = asdict(receipt)
    candidate.pop("pcap_sha256")
    reference = asdict(replace(receipt, segment_id="reference", scope=replace(scope, backend="reference")))
    reference.pop("pcap_sha256")
    return events, {"schema": CANDIDATE_SCHEMA_V2, "candidate_event_sha256": sha256(events).hexdigest(),
                    "receipt_sha256": digest(candidate), "receipt": candidate}, pcap, {"schema": REFERENCE_SCHEMA_V2,
                    "reference_pcap_sha256": sha256(pcap).hexdigest(),
                    "receipt_sha256": digest(reference), "receipt": reference}, bindings


def test_independent_seals_and_fixture_gate():
    events, candidate, pcap, reference, bindings = evidence()
    result = qualify_sealed(events, candidate, pcap, reference, bindings)
    assert result["status"] == "FIXTURE_PASS"
    assert result["live_source_qualification"] == "NOT_ESTABLISHED"
    assert result["provenance"]["candidate_event_sha256"] == sha256(events).hexdigest()
    assert result["provenance"]["reference_pcap_sha256"] == sha256(pcap).hexdigest()
    assert "pcap_sha256" not in candidate["receipt"]


@pytest.mark.parametrize("which", ["events", "pcap", "candidate_receipt", "candidate_metadata", "reference_metadata", "receipt_digest", "schema", "legacy"])
def test_tamper_is_rejected(which):
    events, candidate, pcap, reference, bindings = evidence()
    if which == "events":
        events += b" "
    elif which == "pcap":
        pcap += b" "
    elif which == "candidate_receipt":
        candidate["receipt"]["pcap_sha256"] = sha256(pcap).hexdigest()
    elif which == "candidate_metadata":
        candidate["receipt"]["scope"]["boot_id"] = "changed"
    elif which == "reference_metadata":
        reference["receipt"]["scope"]["boot_id"] = "changed"
    elif which == "receipt_digest":
        candidate["receipt_sha256"] = "0" * 64
    elif which == "legacy":
        candidate["schema"] = "BLIVE1_CANDIDATE_SEAL_V1"
    else:
        candidate["schema"] = REFERENCE_SCHEMA
    with pytest.raises(ValueError):
        qualify_sealed(events, candidate, pcap, reference, bindings)


def test_separate_receipt_digests_are_reported():
    events, candidate, pcap, reference, bindings = evidence()
    result = qualify_sealed(events, candidate, pcap, reference, bindings)
    assert result["provenance"]["candidate_receipt_sha256"] == digest(candidate["receipt"])
    assert result["provenance"]["reference_receipt_sha256"] == digest(reference["receipt"])




def instrumented_evidence():
    events, candidate, pcap, reference, bindings = evidence()
    instrumentation = {"receipt": candidate["receipt"], "clock_samples": []}
    candidate["schema"] = INSTRUMENTED_CANDIDATE_SCHEMA
    candidate["instrumentation"] = instrumentation
    candidate["instrumentation_sha256"] = digest(instrumentation)
    return events, candidate, pcap, reference, bindings


def test_instrumentation_digest_is_reported_for_v3_fixture():
    args = instrumented_evidence()
    result = qualify_sealed(*args)
    assert result["status"] == "FIXTURE_PASS"
    assert result["live_source_qualification"] == "NOT_ESTABLISHED"
    assert result["provenance"]["candidate_instrumentation_sha256"] == digest(args[1]["instrumentation"])


@pytest.mark.parametrize("change", ["metadata", "digest", "missing", "extra", "receipt_mismatch"])
def test_v3_tampered_instrumentation_is_rejected(change):
    events, candidate, pcap, reference, bindings = instrumented_evidence()
    if change == "metadata":
        candidate["instrumentation"]["clock_samples"].append({"unexpected": 1})
    elif change == "digest":
        candidate["instrumentation_sha256"] = "0" * 64
    elif change == "missing":
        del candidate["instrumentation"]
    elif change == "extra":
        candidate["extra"] = "unexpected"
    else:
        candidate["instrumentation"] = {"receipt": {"segment_id": "different"}}
        candidate["instrumentation_sha256"] = digest(candidate["instrumentation"])
    with pytest.raises(ValueError):
        qualify_sealed(events, candidate, pcap, reference, bindings)


def test_baseline_v1_envelopes_remain_supported_with_unbound_receipt_label():
    events, candidate, pcap, reference, bindings = evidence()
    candidate["schema"] = CANDIDATE_SCHEMA
    reference["schema"] = REFERENCE_SCHEMA
    del candidate["receipt_sha256"]
    del reference["receipt_sha256"]
    report = qualify_sealed(events, candidate, pcap, reference, bindings)
    assert report["status"] == "FIXTURE_PASS"
    assert report["live_source_qualification"] == "NOT_ESTABLISHED"
    assert report["provenance"]["candidate_receipt_binding"] == "UNBOUND_LEGACY_V1"
    assert report["provenance"]["reference_receipt_binding"] == "UNBOUND_LEGACY_V1"
    assert report["provenance"]["candidate_receipt_sha256"] is None
    assert report["provenance"]["reference_receipt_sha256"] is None


def test_v2_binding_is_explicitly_labelled():
    report = qualify_sealed(*evidence())
    assert report["provenance"]["candidate_receipt_binding"] == "CANONICAL_SHA256"
    assert report["provenance"]["reference_receipt_binding"] == "CANONICAL_SHA256"
