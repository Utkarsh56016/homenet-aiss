"""Adversarial B-LIVE0 fixtures with hand-written classic PCAP bytes."""

from dataclasses import asdict, replace
from hashlib import sha256
import json
from struct import pack

import pytest

from homenet_aiss.lab_live.b1_contract import Binding, digest
from homenet_aiss.lab_live.blive0_contract import ClockSample, Frame, Receipt, Scope
from homenet_aiss.lab_live.blive0_oracle import qualify


SECOND = 1_000_000_000
SOURCE_MAC, DESTINATION_MAC = "02:00:00:00:00:01", "02:00:00:00:00:02"
SOURCE_IP, DESTINATION_IP = "10.250.42.10", "10.250.42.20"
ETHERNET_ICMP = bytes.fromhex(
    "020000000002 020000000001 0800 "
    "4500 001c 1234 4000 4001 0000 0afa2a0a 0afa2a14 "
    "0800 0000 1234 0001"
)
PCAP_HEADER = pack("<IHHIIII", 0xA1B23C4D, 2, 4, 0, 0, 65535, 1)


def evidence(at_ns=105 * SECOND, *, ready_ns=100 * SECOND, stop_ns=110 * SECOND):
    bindings = (
        Binding("destination", "test-segment", DESTINATION_MAC, DESTINATION_IP, 0, 1000 * SECOND),
        Binding("source", "test-segment", SOURCE_MAC, SOURCE_IP, 0, 1000 * SECOND),
    )
    binding_hash = digest([asdict(binding) for binding in bindings])
    scope = Scope("fixture-boot", 1, 1, "ha-o0", "fixture", "KERNEL_HOST_UTC", 1, 65535, "1" * 64,
                  binding_hash)
    ready = ClockSample(ready_ns, ready_ns - 80 * SECOND, ready_ns - 79 * SECOND)
    stop = ClockSample(stop_ns, stop_ns - 80 * SECOND, stop_ns - 79 * SECOND)
    seconds, nanos = divmod(at_ns, SECOND)
    pcap = PCAP_HEADER + pack("<IIII", seconds, nanos, 42, 42) + ETHERNET_ICMP
    frames = (Frame(0, at_ns, at_ns - 80 * SECOND + 40, 42, 42,
                    SOURCE_MAC, DESTINATION_MAC, SOURCE_IP, DESTINATION_IP,
                    frame_sha256=sha256(ETHERNET_ICMP).hexdigest()),)
    receipt = Receipt(
        "fixture", scope, sha256(pcap).hexdigest(), "2" * 40, ready, stop,
        kernel_drops=0, queue_drops=0, parser_drops=0, submitted_count=1,
    )
    return pcap, frames, receipt, bindings


def check(pcap, frames, receipt, bindings, **options):
    _, _, reference, _ = evidence()
    reference = replace(reference, scope=replace(reference.scope, backend="independent-fixture"))
    return qualify(pcap, frames, receipt, bindings, reference_receipt=reference, **options)


def assert_ineligible(report, reason):
    assert report["status"] == "INELIGIBLE"
    assert report["live_source_qualification"] == "NOT_ESTABLISHED"
    assert reason in report["reasons"]
    assert all(window["status"] == "INELIGIBLE" for window in report["windows"])


@pytest.mark.parametrize(
    ("field", "count", "reason"),
    [
        ("kernel_drops", None, "KERNEL_LOSS_UNKNOWN"),
        ("kernel_drops", 1, "KERNEL_LOSS_REPORTED"),
        ("queue_drops", 1, "QUEUE_LOSS_REPORTED"),
        ("parser_drops", 1, "PARSER_LOSS_REPORTED"),
        ("parser_drops", None, "PARSER_LOSS_UNKNOWN"),
    ],
)
def test_unknown_and_nonzero_loss_never_produce_qualified_intervals(field, count, reason):
    pcap, frames, receipt, bindings = evidence()
    report = check(pcap, frames, replace(receipt, **{field: count}), bindings)
    assert_ineligible(report, reason)
    item = report["loss"][field.removesuffix("_drops")]
    assert item["count"] == count
    assert item["status"] == ("UNKNOWN" if count is None else "FIXTURE_REPORTED")


@pytest.mark.parametrize("boundary", ["ready", "stopped"])
def test_missing_readiness_or_stop_is_not_inferred_from_reference_packets(boundary):
    pcap, frames, receipt, bindings = evidence()
    report = check(pcap, frames, replace(receipt, **{boundary: None}), bindings)
    assert_ineligible(report, "SOCKET_COVERAGE_MISSING")
    assert report["windows"] == []


def test_clock_step_and_suspend_refuse_initially_matching_packets():
    pcap, frames, receipt, bindings = evidence()
    stepped = replace(receipt.stopped, utc_ns=receipt.stopped.utc_ns + SECOND)
    suspended = replace(receipt.stopped, boottime_ns=receipt.stopped.boottime_ns + SECOND)
    assert_ineligible(check(pcap, frames, replace(receipt, stopped=stepped), bindings), "CLOCK_STEP_OR_DRIFT")
    assert_ineligible(check(pcap, frames, replace(receipt, stopped=suspended), bindings),
                      "SUSPEND_OR_CLOCK_DOMAIN_CHANGE")


def test_ordinals_submission_count_and_input_capacity_are_enforced():
    pcap, frames, receipt, bindings = evidence()
    bad_ordinal = (replace(frames[0], ordinal=1),)
    assert_ineligible(check(pcap, bad_ordinal, receipt, bindings), "ORDINAL_OR_SUBMISSION_MISMATCH")
    assert_ineligible(check(pcap, frames, replace(receipt, submitted_count=2), bindings),
                      "ORDINAL_OR_SUBMISSION_MISMATCH")
    with pytest.raises(ValueError, match="bounded"):
        check(pcap, frames * 4097, receipt, bindings)


def test_observed_and_reference_truncation_are_distinct_failures():
    pcap, frames, receipt, bindings = evidence()
    observed = (replace(frames[0], original_length=43),)
    assert_ineligible(check(pcap, observed, receipt, bindings), "OBSERVED_TRUNCATION_OR_LENGTH_ERROR")
    truncated = PCAP_HEADER + pack("<IIII", 105, 0, 42, 43) + ETHERNET_ICMP
    with pytest.raises(ValueError, match="truncated"):
        check(truncated, frames, replace(receipt, pcap_sha256=sha256(truncated).hexdigest()), bindings)


def test_ambiguous_binding_or_rebinding_is_refused():
    pcap, frames, receipt, bindings = evidence()
    ambiguous = (bindings[0], replace(bindings[1], ip=bindings[0].ip))
    with pytest.raises(ValueError, match="ambiguous"):
        check(pcap, frames, receipt, ambiguous)
    rebound = (bindings[0], replace(bindings[1], mac="02:00:00:00:00:03"))
    with pytest.raises(ValueError, match="binding digest"):
        check(pcap, frames, receipt, rebound)
    changed_scope = replace(receipt.scope, binding_sha256=digest([asdict(binding) for binding in rebound]))
    changed = replace(receipt, scope=changed_scope)
    assert_ineligible(check(pcap, frames, changed, rebound), "UNBOUND_OR_EXPIRED_OBSERVED_ENDPOINT")


def test_rotation_overlap_rejects_and_gap_does_not_invent_coverage():
    pcap, frames, receipt, bindings = evidence()
    _, _, overlapping, _ = evidence(99 * SECOND, ready_ns=90 * SECOND, stop_ns=101 * SECOND)
    overlapping = replace(overlapping, segment_id="previous")
    assert_ineligible(check(pcap, frames, receipt, bindings, previous=overlapping),
                      "ROTATION_OVERLAP_OR_REVERSED_CLOCK")
    _, _, separated, _ = evidence(96 * SECOND, ready_ns=90 * SECOND, stop_ns=98 * SECOND)
    report = check(pcap, frames, receipt, bindings, previous=replace(separated, segment_id="previous"))
    assert report["status"] == "FIXTURE_PASS"
    assert report["coverage"]["preceding_gap_ns"] == 2 * SECOND
    assert [window["start_utc_ns"] for window in report["windows"]] == [100 * SECOND, 105 * SECOND]
    assert report["windows"][0]["status"] == "FIXTURE_EMPTY"
    assert report["windows"][1]["status"] == "FIXTURE_OBSERVED"
    assert "LIVE_QUALIFIED" not in json.dumps(report, sort_keys=True)
    assert report["live_source_qualification"] == "NOT_ESTABLISHED"


def test_offline_review_receipt_cannot_upgrade_test_only_harness():
    pcap, frames, receipt, bindings = evidence()
    with pytest.raises(ValueError, match="TEST_ONLY"):
        check(pcap, frames, replace(receipt, purpose="OFFLINE_REVIEW"), bindings)



def test_reference_receipt_is_required_for_positive_comparison():
    pcap, frames, receipt, bindings = evidence()
    report = qualify(pcap, frames, receipt, bindings)
    assert report["status"] == "INELIGIBLE"
    assert report["live_source_qualification"] == "NOT_ESTABLISHED"
    assert all(window["status"] == "INELIGIBLE" for window in report["windows"])


def test_independent_reference_record_capacity():
    pcap, frames, receipt, bindings = evidence()
    repeated = PCAP_HEADER + pcap[len(PCAP_HEADER):] * 4097
    with pytest.raises(ValueError, match="capacity"):
        check(repeated, frames, replace(receipt, pcap_sha256=sha256(repeated).hexdigest()), bindings)


def test_wrong_full_frame_digest_fails_even_with_matching_metadata():
    pcap, frames, receipt, bindings = evidence()
    # A distinct ICMP sequence is invisible to the address/protocol/length tuple.
    changed = ETHERNET_ICMP[:-1] + b"\x02"
    wrong_frame = replace(frames[0], frame_sha256=sha256(changed).hexdigest())
    report = check(pcap, (wrong_frame,), receipt, bindings)
    assert report["status"] == "INELIGIBLE"
    assert report["packet_parity"]["mismatches"]["frame_digest"] == 1
    assert report["live_source_qualification"] == "NOT_ESTABLISHED"
