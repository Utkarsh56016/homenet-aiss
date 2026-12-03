"""Strict, socket-free evidence schema and provenance checks."""

from dataclasses import FrozenInstanceError, asdict, replace

import pytest

from homenet_aiss.lab_live.b1_contract import digest
from homenet_aiss.lab_live.blive0_contract import ClockSample, Frame, Receipt, Scope

SCOPE = Scope("fixture-boot", 123, 2, "ha-o0", "fixture", "KERNEL_HOST_UTC", 1000, 65535,
              "a" * 64, "b" * 64)
READY = ClockSample(5_000_000_000, 2_000_000_000, 3_000_000_000)
STOPPED = ClockSample(6_000_000_000, 3_000_000_000, 4_000_000_000)
FRAME = Frame(0, 5_000_001_000, 2_000_001_050, 47, 47,
              "02:00:00:00:00:01", "02:00:00:00:00:02", "192.0.2.1", "192.0.2.2",
              frame_sha256="e" * 64)
RECEIPT = Receipt("segment", SCOPE, "c" * 64, "d" * 40, READY, STOPPED, 0, 0, 0, 1)


def test_immutable_versioned_round_trip():
    expected = asdict(RECEIPT)
    assert Receipt.from_mapping(expected) == RECEIPT
    assert digest(asdict(Receipt.from_mapping(expected))) == digest(expected)
    assert Frame.from_mapping(asdict(FRAME)) == FRAME
    with pytest.raises(FrozenInstanceError):
        RECEIPT.purpose = "LIVE_CAPTURE"


def test_retains_unknown_and_negative_evidence():
    scope = replace(SCOPE, timestamp_origin="B5_PROCESSING_TIME")
    receipt = replace(RECEIPT, scope=scope, ready=None, stopped=None, kernel_drops=None, submitted_count=None)
    assert Receipt.from_mapping(asdict(receipt)) == receipt
    frame = replace(FRAME, captured_length=40, original_length=47)
    assert Frame.from_mapping(asdict(frame)) == frame
    assert replace(FRAME, original_length=None).original_length is None


@pytest.mark.parametrize("change", [
    {"netns_inode": True}, {"ifindex": 0}, {"interface": "../ha-o0"},
    {"resolution_ns": 10}, {"snaplen": 0}, {"filter_sha256": "g" * 64},
    {"timestamp_origin": "CATALOGUE_GUESS"}, {"binding_sha256": None},
])
def test_invalid_capture_scope(change):
    with pytest.raises(ValueError):
        replace(SCOPE, **change)


@pytest.mark.parametrize("change", [
    {"ordinal": -1}, {"event_time_ns": 0.5}, {"enqueue_monotonic_ns": True},
    {"captured_length": 48, "original_length": 47}, {"dst_ip": "224.0.0.1"},
    {"protocol": 6}, {"dst_mac": FRAME.src_mac}, {"frame_sha256": "unverified"},
])
def test_invalid_frame_evidence(change):
    with pytest.raises(ValueError):
        replace(FRAME, **change)


@pytest.mark.parametrize("change", [
    {"purpose": "LIVE_QUALIFIED"}, {"code_commit": "7" * 64}, {"ready": {}},
    {"queue_drops": False}, {"kernel_drops": -1},
])
def test_invalid_receipts(change):
    with pytest.raises(ValueError):
        replace(RECEIPT, **change)


def test_rejects_unknown_mapping_keys_and_contradictory_clock():
    raw = asdict(RECEIPT)
    del raw["kernel_drops"]
    with pytest.raises(ValueError):
        Receipt.from_mapping(raw)
    raw = asdict(RECEIPT)
    raw["scope"]["live_qualified"] = True
    with pytest.raises(ValueError):
        Receipt.from_mapping(raw)
    with pytest.raises(ValueError):
        ClockSample(10, 5, 4)
