"""Independent offline-review evidence remains distinct from fixture qualification."""
from copy import deepcopy
from dataclasses import asdict, replace
from hashlib import sha256
import json
import struct

import pytest

from homenet_aiss.ingestion.monitor import FILTER
from homenet_aiss.lab_live.b1_contract import Binding, digest
from homenet_aiss.lab_live.blive0_contract import ClockSample, Frame, Receipt, Scope
from homenet_aiss.lab_live.blive1_provenance import (
    INSTRUMENTED_CANDIDATE_SCHEMA, REFERENCE_SCHEMA_V2, qualify_sealed, review_sealed,
)


def sealed_evidence():
    bindings = (
        Binding("a", "topology", "02:00:00:00:00:01", "10.250.42.10", 0, 10_000_000_000),
        Binding("b", "topology", "02:00:00:00:00:02", "10.250.42.20", 0, 10_000_000_000),
    )
    wire = bytes.fromhex("020000000002 020000000001 0800 4500 001c 0000 4000 4001 0000 0afa2a0a 0afa2a14 0800 0000 0000 0000")
    pcap = struct.pack("<IHHIIII", 0xA1B23C4D, 2, 4, 0, 0, 65535, 1)
    pcap += struct.pack("<IIII", 6, 0, len(wire), len(wire)) + wire
    scope = Scope("test-boot", 1234, 17, "ha-o0", "candidate", "KERNEL_HOST_UTC", 1, 65535,
                  sha256(FILTER.encode()).hexdigest(), digest([asdict(binding) for binding in bindings]))
    ready = ClockSample(5_000_000_000, 1_000_000_000, 1_000_000_000)
    stopped = ClockSample(10_000_000_000, 6_000_000_000, 6_000_000_000)
    receipt = Receipt("candidate", scope, "0" * 64, "a" * 40, ready, stopped, 0, 0, 0, 1,
                      purpose="OFFLINE_REVIEW")
    frame = Frame(0, 6_000_000_000, 2_000_000_100, len(wire), len(wire),
                  bindings[0].mac, bindings[1].mac, bindings[0].ip, bindings[1].ip,
                  frame_sha256=sha256(wire).hexdigest())
    events = (json.dumps(asdict(frame)) + "\n").encode()
    candidate = asdict(receipt)
    candidate.pop("pcap_sha256")
    reference = asdict(replace(receipt, segment_id="reference", scope=replace(scope, backend="reference")))
    reference.pop("pcap_sha256")
    samples = [{"utc_ns": 5_000_000_000 + n, "monotonic_ns": 1_000_000_000 + n,
                "boottime_ns": 1_000_000_000 + n, "uncertainty_ns": 1}
               for n in range(0, 5_000_000_001, 1_000_000_000)]
    instrumentation = {"receipt": candidate, "clock_samples": samples, "socket_stats": {"kernel_drops": 0},
                       "capture_completeness": "UNKNOWN"}
    seal = {"schema": INSTRUMENTED_CANDIDATE_SCHEMA, "candidate_event_sha256": sha256(events).hexdigest(),
            "receipt_sha256": digest(candidate), "receipt": candidate,
            "instrumentation_sha256": digest(instrumentation), "instrumentation": instrumentation}
    ref = {"schema": REFERENCE_SCHEMA_V2, "reference_pcap_sha256": sha256(pcap).hexdigest(),
           "receipt_sha256": digest(reference), "receipt": reference}
    return events, seal, pcap, ref, bindings


def review(*args):
    events, candidate, _, _, _ = args
    seal_bytes = json.dumps(candidate).encode()
    marker = json.dumps({"schema": "BLIVE1_CANDIDATE_FINAL_V1",
                         "event_sha256": sha256(events).hexdigest(),
                         "candidate_seal_sha256": sha256(seal_bytes).hexdigest()}).encode()
    return review_sealed(*args, candidate_seal_bytes=seal_bytes, finalized_bytes=marker)


def test_unknown_candidate_clock_origin_remains_ineligible():
    events, candidate, pcap, reference, bindings = sealed_evidence()
    candidate["receipt"]["scope"]["timestamp_origin"] = "UNKNOWN"
    candidate["receipt_sha256"] = digest(candidate["receipt"])
    candidate["instrumentation_sha256"] = digest(
        candidate["instrumentation"]
    )
    report = review(events, candidate, pcap, reference, bindings)
    assert report["status"] == "INELIGIBLE"
    assert report["live_source_qualification"] == "NOT_ESTABLISHED"
    assert "UNAPPROVED_TIMESTAMP_ORIGIN" in report["reasons"]


def test_review_reports_parity_but_does_not_qualify_source():
    args = sealed_evidence()
    report = review(*args)
    assert report["schema"] == "B_LIVE1_OFFLINE_REVIEW_REPORT_V1"
    assert report["status"] == "INELIGIBLE"
    assert report["live_source_qualification"] == "NOT_ESTABLISHED"
    assert report["packet_parity"]["mismatches"]["frame_digest"] == 0
    assert report["loss"]["kernel"]["status"] == "SOURCE_REPORTED"
    assert report["reference_loss"]["kernel"]["status"] == "SOURCE_REPORTED"
    assert "CAPTURE_COMPLETENESS_UNKNOWN" in report["reasons"]
    assert all(window["status"] == "INELIGIBLE" for window in report["windows"])
    with pytest.raises(ValueError, match="TEST_ONLY"):
        qualify_sealed(*args)


@pytest.mark.parametrize("field", ["candidate_event", "reference_pcap", "candidate_receipt", "reference_receipt",
                                   "instrumentation", "candidate_schema", "reference_schema"])
def test_cross_source_or_receipt_tampering_is_refused(field):
    events, candidate, pcap, reference, bindings = sealed_evidence()
    candidate, reference = deepcopy(candidate), deepcopy(reference)
    if field == "candidate_event":
        events += b" "
    elif field == "reference_pcap":
        pcap += b" "
    elif field == "candidate_receipt":
        candidate["receipt"]["scope"]["boot_id"] = "other"
    elif field == "reference_receipt":
        reference["receipt"]["scope"]["boot_id"] = "other"
    elif field == "instrumentation":
        candidate["instrumentation"]["clock_samples"][1]["utc_ns"] += 500
    elif field == "candidate_schema":
        candidate["schema"] = "BLIVE1_CANDIDATE_SEAL_V1"
    else:
        reference["schema"] = "BLIVE1_REFERENCE_SEAL_V1"
    with pytest.raises(ValueError):
        review(events, candidate, pcap, reference, bindings)


@pytest.mark.parametrize("change,reason", [
    ("kernel", "KERNEL_COUNTER_UNKNOWN_OR_INCONSISTENT"),
    ("clock", "CLOCK_DISCONTINUITY_OR_SAMPLING_GAP"),
    ("boundary", "CLOCK_BOUNDARY_MISMATCH"),
])
def test_self_consistent_but_inadequate_telemetry_is_ineligible(change, reason):
    events, candidate, pcap, reference, bindings = sealed_evidence()
    instrumentation = candidate["instrumentation"]
    if change == "kernel":
        instrumentation["socket_stats"]["kernel_drops"] = None
    elif change == "clock":
        instrumentation["clock_samples"][1]["utc_ns"] += 30_000_000
    else:
        instrumentation["clock_samples"][0]["utc_ns"] += 1
    candidate["instrumentation_sha256"] = digest(instrumentation)
    report = review(events, candidate, pcap, reference, bindings)
    assert reason in report["reasons"]
    assert report["live_source_qualification"] == "NOT_ESTABLISHED"


def test_offline_scope_is_limited_to_owned_endpoints():
    events, candidate, pcap, reference, bindings = sealed_evidence()
    bindings = (replace(bindings[0], ip="192.0.2.1"), bindings[1])
    with pytest.raises(ValueError, match="owned-lab"):
        review(events, candidate, pcap, reference, bindings)



def test_rehashed_but_foreign_filters_are_refused():
    events, candidate, pcap, reference, bindings = sealed_evidence()
    candidate["receipt"]["scope"]["filter_sha256"] = "f" * 64
    candidate["receipt_sha256"] = digest(candidate["receipt"])
    candidate["instrumentation_sha256"] = digest(candidate["instrumentation"])
    reference["receipt"]["scope"]["filter_sha256"] = "f" * 64
    reference["receipt_sha256"] = digest(reference["receipt"])
    with pytest.raises(ValueError, match="owned-lab"):
        review(events, candidate, pcap, reference, bindings)



def test_finalized_marker_and_exact_seal_bytes_are_required():
    events, candidate, pcap, reference, bindings = sealed_evidence()
    seal = json.dumps(candidate).encode()
    marker = {"schema": "BLIVE1_CANDIDATE_FINAL_V1",
              "event_sha256": sha256(events).hexdigest(),
              "candidate_seal_sha256": sha256(seal).hexdigest()}
    args = (events, candidate, pcap, reference, bindings)
    for bad in (b"", b"{}", json.dumps({**marker, "event_sha256": "0" * 64}).encode()):
        with pytest.raises(ValueError, match="finalization"):
            review_sealed(*args, candidate_seal_bytes=seal, finalized_bytes=bad)
    with pytest.raises(ValueError, match="finalization"):
        review_sealed(*args, candidate_seal_bytes=seal + b" ", finalized_bytes=json.dumps(marker).encode())
