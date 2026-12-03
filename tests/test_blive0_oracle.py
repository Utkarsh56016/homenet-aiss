"""Rootless independent fixtures with hand-packed classic Ethernet PCAP records."""

from dataclasses import asdict, replace
from hashlib import sha256
from struct import pack

import pytest

from homenet_aiss.lab_live.b1_contract import Binding, digest
from homenet_aiss.lab_live.blive0_contract import ClockSample, Frame, Receipt, Scope
from homenet_aiss.lab_live.blive0_oracle import CLOCK_TOLERANCE_NS, qualify

NS = 1_000_000_000
BASE = 1_700_000_000 * NS
HOST1 = "02:00:00:00:00:01", "192.0.2.1"
HOST2 = "02:00:00:00:00:02", "192.0.2.2"
FORWARD = bytes.fromhex(
    "0200000000020200000000010800"
    "4500001c0000400040010000c0000201c0000202"
    "0800000000000000"
)
REVERSE = bytes.fromhex(
    "0200000000010200000000020800"
    "4500001c0000400040010000c0000202c0000201"
    "0000000000000000"
)


def inputs(*, reference_resolution=1000, observed_resolution=None, endian="<", empty=False):
    reference_magic = 0xA1B2C3D4 if reference_resolution == 1000 else 0xA1B23C4D
    ready, stopped = ClockSample(BASE, 20 * NS, 30 * NS), ClockSample(BASE + 10 * NS, 30 * NS, 40 * NS)
    bindings = (Binding("a", "fixture", *HOST1, BASE, BASE + 20 * NS),
                Binding("b", "fixture", *HOST2, BASE, BASE + 20 * NS))
    scope = Scope(
        boot_id="12345678-1234-4234-8234-123456789abc", netns_inode=100, ifindex=2, interface="ha-o0",
        backend="fixture", timestamp_origin="KERNEL_HOST_UTC",
        resolution_ns=observed_resolution or reference_resolution, snaplen=65535,
        filter_sha256="b" * 64, binding_sha256=digest([asdict(item) for item in bindings]),
    )
    pcap = pack(endian + "IHHIIII", reference_magic, 2, 4, 0, 0, 65535, 1)
    events = []
    offsets = () if empty else ((5 * NS - reference_resolution, FORWARD, HOST1, HOST2),
                                (5 * NS, REVERSE, HOST2, HOST1))
    for ordinal, (offset, raw, source, destination) in enumerate(offsets):
        event_ns = BASE + offset
        seconds, fraction_ns = divmod(event_ns, NS)
        pcap += pack(endian + "IIII", seconds, fraction_ns // reference_resolution, len(raw), len(raw)) + raw
        events.append(Frame(
            ordinal=ordinal, event_time_ns=event_ns, enqueue_monotonic_ns=20 * NS + offset + 1000,
            captured_length=len(raw), original_length=len(raw), src_mac=source[0], src_ip=source[1],
            dst_mac=destination[0], dst_ip=destination[1], frame_sha256=sha256(raw).hexdigest(),
        ))
    receipt = Receipt(
        segment_id="fixture-01", scope=scope, pcap_sha256=sha256(pcap).hexdigest(), code_commit="a" * 40,
        ready=ready, stopped=stopped, kernel_drops=0, queue_drops=0, parser_drops=0, submitted_count=len(events),
    )
    return pcap, tuple(events), receipt, bindings



def reference_for(receipt, *, resolution=None):
    return replace(receipt, scope=replace(receipt.scope, backend="independent-fixture",
                                          resolution_ns=resolution or receipt.scope.resolution_ns))


def compare(pcap, frames, receipt, bindings, **kwargs):
    return qualify(pcap, frames, receipt, bindings,
                   reference_receipt=reference_for(receipt), **kwargs)


@pytest.mark.parametrize(("resolution", "endian"), [(1, "<"), (1, ">"), (1000, "<"), (1000, ">")])
def test_reference_precision_half_open_boundary_and_full_frame_parity(resolution, endian):
    pcap, frames, receipt, bindings = inputs(reference_resolution=resolution, endian=endian)
    report = compare(pcap, frames, receipt, tuple(reversed(bindings)))
    assert report["status"] == "FIXTURE_PASS"
    assert report["live_source_qualification"] == "NOT_ESTABLISHED"
    assert report["timestamp_parity"] == {
        "reference_resolution_ns": resolution, "observed_resolution_ns": resolution,
        "max_absolute_delta_ns": 0, "difference_bound_ns": resolution, "same_window_required": True,
    }
    assert report["packet_parity"]["observed_directions"] == {"a->b": 1, "b->a": 1}
    assert report["packet_parity"]["observed_directions"] == report["packet_parity"]["reference_directions"]
    assert not any(report["packet_parity"]["mismatches"].values())
    assert [(row["start_utc_ns"], row["observations"]) for row in report["windows"]] == [
        (BASE, 1), (BASE + 5 * NS, 1),
    ]
    assert report == compare(pcap, frames, receipt, bindings)


def test_within_precision_crossing_exact_boundary_still_fails():
    pcap, frames, receipt, bindings = inputs(observed_resolution=1)
    changed = (replace(frames[0], event_time_ns=BASE + 5 * NS), frames[1])
    report = qualify(pcap, changed, receipt, bindings, reference_receipt=reference_for(receipt, resolution=1000))
    assert report["packet_parity"]["mismatches"]["timestamp"] == 0
    assert "WINDOW_PARITY_MISMATCH" in report["reasons"]


@pytest.mark.parametrize(("field", "value", "reason"), [
    ("kernel_drops", None, "KERNEL_LOSS_UNKNOWN"),
    ("kernel_drops", 1, "KERNEL_LOSS_REPORTED"),
    ("queue_drops", 1, "QUEUE_LOSS_REPORTED"),
    ("parser_drops", 1, "PARSER_LOSS_REPORTED"),
    ("ready", None, "SOCKET_COVERAGE_MISSING"),
    ("submitted_count", 3, "ORDINAL_OR_SUBMISSION_MISMATCH"),
    ("pcap_sha256", "1" * 64, "PCAP_HASH_MISMATCH"),
])
def test_receipt_failures_are_explicit_and_keep_fixture_unqualified(field, value, reason):
    pcap, frames, receipt, bindings = inputs()
    report = compare(pcap, frames, replace(receipt, **{field: value}), bindings)
    assert report["status"] == "INELIGIBLE"
    assert report["live_source_qualification"] == "NOT_ESTABLISHED"
    assert reason in report["reasons"]
    assert all(row["status"] == "INELIGIBLE" for row in report["windows"])
    if field == "kernel_drops":
        assert report["loss"]["kernel"] == {
            "status": "UNKNOWN" if value is None else "FIXTURE_REPORTED", "count": value,
        }


@pytest.mark.parametrize(("changes", "reason"), [
    ({"utc_ns": BASE + 10 * NS + CLOCK_TOLERANCE_NS + 1}, "CLOCK_STEP_OR_DRIFT"),
    ({"boottime_ns": 41 * NS}, "SUSPEND_OR_CLOCK_DOMAIN_CHANGE"),
])
def test_clock_step_or_suspend_invalidates_span(changes, reason):
    pcap, frames, receipt, bindings = inputs()
    report = compare(pcap, frames, replace(receipt, stopped=replace(receipt.stopped, **changes)), bindings)
    assert report["status"] == "INELIGIBLE"
    assert reason in report["reasons"]


def test_empty_coverage_needs_qualified_bounds_without_filling_a_prior_gap():
    pcap, frames, receipt, bindings = inputs(empty=True)
    prior = replace(receipt, segment_id="fixture-00", pcap_sha256="2" * 64, ready=None,
                    stopped=ClockSample(BASE - NS, 19 * NS, 29 * NS))
    missing = compare(pcap, frames, receipt, bindings, previous=prior)
    assert "PREVIOUS_COVERAGE_MISSING" in missing["reasons"]
    prior = replace(prior, ready=ClockSample(BASE - 2 * NS, 18 * NS, 28 * NS))
    report = compare(pcap, frames, receipt, bindings, previous=prior)
    assert report["status"] == "FIXTURE_PASS"
    assert report["coverage"]["preceding_gap_ns"] == NS
    assert [row["status"] for row in report["windows"]] == ["FIXTURE_EMPTY", "FIXTURE_EMPTY"]
    assert report["windows"][0]["start_utc_ns"] == BASE
    overlap = compare(pcap, frames, receipt, bindings,
                      previous=replace(prior, stopped=ClockSample(BASE + NS, 21 * NS, 31 * NS)))
    assert "ROTATION_OVERLAP_OR_REVERSED_CLOCK" in overlap["reasons"]


def test_full_digest_and_binding_fail_closed():
    pcap, frames, receipt, bindings = inputs()
    changed = (replace(frames[0], frame_sha256="c" * 64), frames[1])
    report = compare(pcap, changed, receipt, bindings)
    assert "FRAME_DIGEST_PARITY_MISMATCH" in report["reasons"]
    report = compare(pcap, (replace(frames[0], frame_sha256=None), frames[1]), receipt, bindings)
    assert "OBSERVED_FRAME_DIGEST_MISSING" in report["reasons"]
    changed_scope_binding = replace(bindings[1], ip="192.0.2.3")
    with pytest.raises(ValueError, match="binding digest"):
        compare(pcap, frames, receipt, (bindings[0], changed_scope_binding))
    with pytest.raises(ValueError, match="ambiguous"):
        compare(pcap, frames, receipt, (bindings[0], bindings[0]))


def test_reference_truncation_and_record_cap_are_rejected():
    pcap, frames, receipt, bindings = inputs()
    with pytest.raises(ValueError, match="incomplete reference PCAP record payload"):
        compare(pcap[:-1], frames, receipt, bindings)
    with pytest.raises(ValueError, match="record capacity|packet capacity"):
        compare(pcap[:24] + pcap[24:82] * 4097, (), receipt, bindings)
    large_frame = FORWARD.ljust(65536, b"\x00")
    header = pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, len(large_frame), 1)
    record = pack("<IIII", BASE // NS, 0, len(large_frame), len(large_frame))
    with pytest.raises(ValueError, match="iterator byte limit"):
        qualify(header + record + large_frame, (), receipt, bindings)


def test_reference_is_required_and_its_metadata_is_checked_independently():
    pcap, frames, receipt, bindings = inputs()
    missing = qualify(pcap, frames, receipt, bindings)
    assert missing["status"] == "INELIGIBLE"
    assert "REFERENCE_RECEIPT_MISSING" in missing["reasons"]
    reference = replace(reference_for(receipt), kernel_drops=None)
    report = qualify(pcap, frames, receipt, bindings, reference_receipt=reference)
    assert "REFERENCE_KERNEL_LOSS_UNKNOWN" in report["reasons"]
    assert report["reference_loss"]["kernel"]["status"] == "UNKNOWN"
    same = qualify(pcap, frames, receipt, bindings, reference_receipt=receipt)
    assert "REFERENCE_BACKEND_NOT_DISTINCT" in same["reasons"]
    foreign = replace(reference, scope=replace(reference.scope, ifindex=99))
    result = qualify(pcap, frames, receipt, bindings, reference_receipt=foreign)
    assert "REFERENCE_TAP_MISMATCH" in result["reasons"]


def test_shared_intersection_no_full_bin_and_partial_exclusion():
    pcap, frames, receipt, bindings = inputs(empty=True)
    reference = reference_for(receipt)
    just_after_start = ClockSample(BASE + 1, 20 * NS + 1, 30 * NS + 1)
    narrower = replace(reference, ready=just_after_start)
    report = qualify(pcap, frames, receipt, bindings, reference_receipt=narrower)
    assert report["status"] == "FIXTURE_PASS"
    assert [row["status"] for row in report["windows"]] == ["INELIGIBLE", "FIXTURE_EMPTY"]
    partial_stop = ClockSample(BASE + 9 * NS, 29 * NS, 39 * NS)
    report = qualify(pcap, frames, receipt, bindings, reference_receipt=replace(narrower, stopped=partial_stop))
    assert report["status"] == "INELIGIBLE"
    assert "NO_FULLY_SHARED_WINDOW" in report["reasons"]
