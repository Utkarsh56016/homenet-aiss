"""Independent expectations for feature-only B1 window aggregation."""

from dataclasses import replace
import hashlib
import struct

import pytest

from homenet_aiss.lab_live.b1_contract import Binding, Frame, Receipt
from homenet_aiss.lab_live.b1_windows import aggregate, vector_sha256

SECOND = 1_000_000_000
A = ("02:00:00:00:00:0a", "10.250.42.10")
B = ("02:00:00:00:00:0b", "10.250.42.20")
BINDINGS = (
    Binding("device-a", "lab", *A, 0, 60 * SECOND),
    Binding("device-b", "lab", *B, 0, 60 * SECOND),
)


def receipt(*, first=0, last=2, start=0, end=15 * SECOND):
    return Receipt(
        "PCAP_REPLAY", "run", "stream", "segment", "1" * 64, "2" * 64, "lab",
        start, end, first, last, "PCAP_RECORD", 1, 1, 65_535,
        0, 0, 0, True, True, "3" * 64,
    )


def frame(sequence, timestamp, length=64, *, src=A, dst=B):
    return Frame(
        "PCAP_REPLAY", "run", "stream", "segment", sequence, timestamp,
        "PCAP_RECORD", 1, 1, 65_535, length, length, False,
        src[0], dst[0], src[1], dst[1], 1, 60 * SECOND,
    )


def test_hand_calculated_direction_bytes_boundaries_and_hash():
    # A sends 64 and receives 96 bytes in [0,5s); the hit at 5s starts the next bin.
    events = [frame(0, 0), frame(1, 5 * SECOND - 1, 96, src=B, dst=A), frame(2, 5 * SECOND, 88)]
    a0, b0, a1, b1, a2, b2 = aggregate(events, receipt(), reversed(BINDINGS))
    assert a0["features"] == [2.0, 0.5, 80.0] == b0["features"]
    assert a1["features"] == [1.0, 1.0, 88.0]
    assert b1["features"] == [1.0, 0.0, 88.0]
    expected = hashlib.sha256(struct.pack("<ddd", 2.0, 0.5, 80.0)).hexdigest()
    assert a0["vector_sha256"] == expected
    assert a0["provenance"]["packet_ordinals"] == [0, 1]
    assert a1["provenance"]["packet_ordinals"] == [2]
    assert len({row["window_id"] for row in (a0, b0, a1, b1, a2, b2)}) == 6
    assert a2["status"] == b2["status"] == "EMPTY"
    assert a2["features"] is b2["vector_sha256"] is None


def test_reordering_ties_and_identical_replay_are_deterministic():
    original = [frame(0, SECOND), frame(1, SECOND), frame(2, SECOND + 100_000_000)]
    duplicate = replace(original[1], processing_time_ns=100 * SECOND)
    reordered = [original[2], original[1], duplicate, original[0]]
    expected = aggregate(original, receipt(), BINDINGS)
    assert aggregate(reordered, receipt(), BINDINGS) == expected
    assert expected[0]["features"] == [3.0, 1.0, 64.0]
    assert expected[0]["provenance"]["packet_ordinals"] == [0, 1, 2]
    with pytest.raises(ValueError, match="sequence reused"):
        aggregate([*original, frame(1, SECOND, 128)], receipt(), BINDINGS)


def test_late_frame_and_partial_session_are_ineligible():
    source = receipt(last=1, start=1, end=11 * SECOND)
    rows = aggregate([frame(0, 6 * SECOND), frame(1, 1)], source, BINDINGS)
    assert rows[0]["reason"] == ["LATE_FRAME", "PARTIAL_WINDOW"]
    assert rows[0]["features"] is None
    assert rows[2]["status"] == "ELIGIBLE"
    assert rows[4]["reason"] == ["PARTIAL_WINDOW"]


def test_loss_and_sequence_gaps_never_produce_a_vector():
    events = [frame(0, 0), frame(2, SECOND)]
    rows = aggregate(events, replace(receipt(), kernel_drops=None), BINDINGS)
    assert all(row["reason"] == ["SEQUENCE_GAP", "UNQUALIFIED_COVERAGE"] for row in rows)
    assert all(row["features"] is None for row in rows)


def test_conflicting_or_expired_endpoints_and_short_span():
    spoof = ("02:00:00:00:00:0c", A[1])
    rows = aggregate([frame(0, 0, src=spoof)], receipt(last=0), BINDINGS)
    assert rows[0]["reason"] == ["UNAPPROVED_ENDPOINT"]
    assert rows[2]["status"] == "EMPTY"
    expired = (replace(BINDINGS[0], valid_until_ns=SECOND), BINDINGS[1])
    result = aggregate([frame(0, SECOND)], receipt(last=0), expired)
    assert all(row["status"] == "INELIGIBLE" for row in result[:2])
    with pytest.raises(ValueError, match="ambiguous"):
        aggregate([], receipt(first=None, last=None), (*BINDINGS, replace(BINDINGS[0], device_id="alias")))


def test_resource_caps_and_empty_coverage():
    # All timestamps tie, so even a legal dense stream saturates the reorder buffer.
    dense = (frame(i, SECOND) for i in range(1025))
    rows = aggregate(dense, receipt(last=1024), BINDINGS)
    assert rows[0]["reason"] == ["REORDER_BUFFER_FULL"]
    assert rows[0]["vector_sha256"] is None
    with pytest.raises(ValueError, match="window capacity"):
        aggregate([], receipt(first=None, last=None, end=1000 * SECOND), BINDINGS)
    empty = aggregate([], receipt(first=None, last=None), BINDINGS)
    assert all(row["status"] == "EMPTY" and row["packet_count"] == 0 for row in empty)
    with pytest.raises(ValueError, match="binding capacity"):
        aggregate([], receipt(first=None, last=None), iter(BINDINGS * 9))
    with pytest.raises(ValueError, match="input record capacity"):
        aggregate((frame(0, 0) for _ in range(4097)), receipt(first=0, last=0), BINDINGS)


def test_adjacent_partial_segments_do_not_form_a_qualified_bin():
    before = aggregate([frame(0, SECOND)], receipt(last=0, end=3 * SECOND), BINDINGS)
    other_receipt = replace(receipt(last=0, start=3 * SECOND, end=5 * SECOND), segment_id="later")
    after = aggregate([replace(frame(0, 3 * SECOND), segment_id="later")], other_receipt, BINDINGS)
    assert all(row["reason"] == ["PARTIAL_WINDOW"] for row in (*before, *after))
    assert len({row["window_id"] for row in (*before, *after)}) == 4


def test_absent_coverage_fails_and_clock_break_abstains():
    unknown = replace(receipt(), coverage_start_ns=None, coverage_end_ns=None, coverage_verified=False)
    with pytest.raises(ValueError, match="usable interval"):
        aggregate([], unknown, BINDINGS)
    clock_break = replace(receipt(first=0, last=0), clock_continuous=False)
    assert all(row["reason"] == ["UNQUALIFIED_COVERAGE"]
               for row in aggregate([frame(0, SECOND)], clock_break, BINDINGS))


@pytest.mark.parametrize("features", ([0.0, 1, float("nan")], [1, 2], [True, 1, 2], [10**400, 1, 2]))
def test_vector_hash_rejects_malformed_values(features):
    with pytest.raises(ValueError, match="feature vector"):
        vector_sha256(features)
    assert vector_sha256([0, -0.0, 0]) == hashlib.sha256(bytes(24)).hexdigest()
