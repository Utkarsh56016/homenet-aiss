from dataclasses import FrozenInstanceError, asdict, replace
from hashlib import sha256

import pytest

from homenet_aiss.lab_live.b1_contract import (
    Binding,
    Frame,
    LIVE_ORIGIN,
    PCAP_ORIGIN,
    Receipt,
    canonical_bytes,
    digest,
)


def _frame() -> Frame:
    return Frame(
        "PCAP_REPLAY", "run1", "tap", "segment1", 0, 5_000_000_000, PCAP_ORIGIN,
        1000, 1, 65535, 98, 98, False, "02:00:00:00:00:01", "02:00:00:00:00:02",
        "192.0.2.10", "192.0.2.11", 1, 50_000_000_123,
    )


def _receipt() -> Receipt:
    return Receipt(
        "PCAP_REPLAY", "run1", "tap", "segment1", "a" * 64, "b" * 64, "lab1",
        5_000_000_000, 10_000_000_000, 0, 3, PCAP_ORIGIN, 1000, 1, 65535,
        0, 0, 0, True, True, "c" * 64,
    )


def test_canonical_serialization_and_hash_use_exact_utf8():
    encoded = b'{"a":"\xc2\xb5","z":[3,true]}'
    assert canonical_bytes({"z": (3, True), "a": "\u00b5"}) == encoded
    assert digest({"a": "\u00b5", "z": [3, True]}) == sha256(encoded).hexdigest()
    with pytest.raises(ValueError):
        canonical_bytes({"z": float("inf")})
    with pytest.raises(ValueError, match="keys must be strings"):
        canonical_bytes({"nested": [{1: "ambiguous"}]})


def test_frame_immutable_stable_identity_and_integer_capture_time():
    frame = _frame()
    assert frame.identity == ("PCAP_REPLAY", "run1", "tap", "segment1", 0)
    assert frame.event_time_ns == 5_000_000_000
    assert frame.processing_time_ns == 50_000_000_123
    assert frame.identity != replace(frame, sequence=1).identity
    assert Frame(**asdict(frame)) == frame
    with pytest.raises(FrozenInstanceError):
        frame.sequence = 3


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("schema", "bogus"), ("sequence", True), ("event_time_ns", 5e9),
        ("event_time_ns", 5_000_000_001), ("timestamp_origin", "PROCESSING_CLOCK"),
        ("timestamp_origin", LIVE_ORIGIN), ("resolution_ns", 1.0), ("link_type", 113),
        ("captured_length", 41), ("original_length", None), ("original_length", 99),
        ("snaplen", 96), ("truncated", True), ("truncated", 0), ("protocol", 6),
        ("dst_ip", "2001:db8::1"), ("dst_ip", "192.0.2.10"), ("dst_ip", "224.0.0.1"),
        ("src_mac", "ff:ff:ff:ff:ff:ff"), ("src_mac", "00:00:00:00:00:00"),
        ("processing_time_ns", float("nan")), ("boot_id", "live"),
        ("run_id", "../unsafe"), ("enqueue_monotonic_ns", 0),
    ],
)
def test_frame_rejects_malformed_or_unsupported_inputs(field, value):
    with pytest.raises(ValueError):
        replace(_frame(), **{field: value})


def test_live_clock_requires_boot_and_monotonic_provenance():
    with pytest.raises(ValueError):
        replace(_frame(), source_kind="LIVE_CAPTURE_EVENT", timestamp_origin=LIVE_ORIGIN)
    frame = replace(
        _frame(), source_kind="LIVE_CAPTURE_EVENT", timestamp_origin=LIVE_ORIGIN,
        boot_id="boot-1", enqueue_monotonic_ns=12,
    )
    receipt = replace(
        _receipt(), source_kind="LIVE_CAPTURE_EVENT", timestamp_origin=LIVE_ORIGIN,
        boot_id="boot-1",
    )
    receipt.validate_frame(frame)
    with pytest.raises(ValueError, match="boot_id"):
        receipt.validate_frame(replace(frame, boot_id="boot-2"))


def test_receipt_separates_coverage_attestation_and_structural_membership():
    receipt = _receipt()
    assert receipt.identity == _frame().identity[:-1]
    assert receipt.qualified is True
    receipt.validate_frame(_frame())
    assert replace(receipt, clock_continuous=False).qualified is False
    assert replace(receipt, kernel_drops=None).qualified is False
    assert replace(receipt, queue_drops=1).qualified is False
    assert replace(receipt, parse_errors=1).qualified is False
    assert replace(receipt, coverage_verified=False, evidence_sha256=None).qualified is False
    unknown = replace(
        receipt, coverage_start_ns=None, coverage_end_ns=None,
        coverage_verified=False, evidence_sha256=None,
    )
    unknown.validate_frame(_frame())
    assert unknown.qualified is False

    with pytest.raises(ValueError, match="frame identity"):
        receipt.validate_frame(replace(_frame(), segment_id="segment2"))
    with pytest.raises(ValueError, match="snaplen"):
        receipt.validate_frame(replace(_frame(), snaplen=1500))
    with pytest.raises(ValueError, match="outside receipt coverage"):
        receipt.validate_frame(replace(_frame(), event_time_ns=10_000_000_000))
    with pytest.raises(ValueError, match="outside receipt bounds"):
        receipt.validate_frame(replace(_frame(), sequence=4))


@pytest.mark.parametrize(
    "changes",
    [
        {"schema": None}, {"source_sha256": "hash"}, {"config_sha256": "A" * 64},
        {"evidence_sha256": "a" * 64}, {"evidence_sha256": None},
        {"coverage_end_ns": None}, {"coverage_end_ns": 5_000_000_000},
        {"first_sequence": 4}, {"last_sequence": None}, {"coverage_verified": 1},
        {"kernel_drops": -1}, {"parse_errors": False}, {"clock_continuous": "true"},
    ],
)
def test_receipt_rejects_contradictions_and_malformed_claims(changes):
    with pytest.raises(ValueError):
        replace(_receipt(), **changes)


def test_empty_receipt_is_valid_but_accepts_no_frame():
    empty = replace(_receipt(), first_sequence=None, last_sequence=None)
    assert empty.qualified
    with pytest.raises(ValueError, match="outside receipt bounds"):
        empty.validate_frame(_frame())


def test_binding_version_hash_scope_and_interval():
    binding = Binding("device1", "lab1", "02:00:00:00:00:01", "192.0.2.10", 0, 10)
    assert digest(asdict(binding)) != digest(asdict(replace(binding, valid_until_ns=11)))
    with pytest.raises(ValueError, match="binding interval"):
        replace(binding, valid_until_ns=0)
    with pytest.raises(ValueError, match="topology identity"):
        replace(binding, topology_id=None)
