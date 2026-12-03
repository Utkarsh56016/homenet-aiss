"""Independent byte fixtures for rootless B1 PCAP normalization."""

from dataclasses import asdict, replace
from hashlib import sha256
import json
import os
from struct import pack

import pytest

from homenet_aiss.lab_live.b1_contract import Receipt
from homenet_aiss.lab_live.b1_replay import (
    MAX_RECORDS,
    MAX_SEGMENT_BYTES,
    read_pcap,
    read_receipt,
)


# Synthetic Ethernet + IPv4 + ICMP echo headers, built without any packet library.
_PACKET = bytes.fromhex(
    "020000000002 020000000001 0800 "
    "4500 001c 0000 4000 4001 0000 c0000201 c0000202 "
    "0800 0000 0000 0000"
)
_PROCESSING_TIME = 8_000_000_011


def _header(endian="<", resolution=1, *, snaplen=65535, linktype=1):
    return pack(endian + "IHHIIII", 0xA1B2C3D4 if resolution == 1000 else 0xA1B23C4D,
                2, 4, 0, 0, snaplen, linktype)


def _record(endian="<", seconds=5, fraction=0, packet=_PACKET, *, captured=None, original=None):
    captured = len(packet) if captured is None else captured
    original = len(packet) if original is None else original
    return pack(endian + "IIII", seconds, fraction, captured, original) + packet


def _fixture(tmp_path, raw, *, count=1, resolution=1):
    path = tmp_path / "synthetic.pcap"
    path.write_bytes(raw)
    receipt = Receipt(
        "PCAP_REPLAY", "test-run", "test-stream", "test-segment",
        sha256(raw).hexdigest(), "1" * 64, "test-topology", 0, 10_000_000_000,
        0 if count else None, count - 1 if count else None,
        "PCAP_RECORD", resolution, 1, 65535, 0, 0, 0, True, True, "2" * 64,
    )
    return path, receipt


@pytest.mark.parametrize("endian", ["<", ">"])
@pytest.mark.parametrize("resolution", [1, 1000])
def test_exact_integer_timestamp_packet_order_and_endpoint_metadata(tmp_path, endian, resolution):
    fractional = 1_000_000_000 // resolution - 1
    raw = (_header(endian, resolution) + _record(endian, 5)
           + _record(endian, 4, fractional) + _record(endian, 5))
    path, receipt = _fixture(tmp_path, raw, count=3, resolution=resolution)
    frames = read_pcap(path, receipt, processing_time_ns=_PROCESSING_TIME)
    assert [frame.event_time_ns for frame in frames] == [5_000_000_000, 5_000_000_000 - resolution, 5_000_000_000]
    assert [frame.sequence for frame in frames] == [0, 1, 2]
    assert len({frame.identity for frame in frames}) == 3
    for frame in frames:
        assert frame.source_kind == "PCAP_REPLAY"
        assert frame.timestamp_origin == "PCAP_RECORD"
        assert frame.resolution_ns == resolution
        assert frame.processing_time_ns == _PROCESSING_TIME
        assert frame.src_ip == "192.0.2.1" and frame.dst_ip == "192.0.2.2"
        assert frame.src_mac == "02:00:00:00:00:01" and frame.dst_mac == "02:00:00:00:00:02"
        assert frame.protocol == 1
        assert frame.captured_length == frame.original_length == 42
        assert not frame.truncated
    assert path.read_bytes() == raw


def test_empty_pcap_requires_independent_coverage_declaration(tmp_path):
    path, receipt = _fixture(tmp_path, _header(), count=0)
    assert read_pcap(path, receipt, processing_time_ns=_PROCESSING_TIME) == ()
    unknown = replace(receipt, coverage_start_ns=None, coverage_end_ns=None,
                      coverage_verified=False, evidence_sha256=None)
    with pytest.raises(ValueError, match="externally declared coverage"):
        read_pcap(path, unknown, processing_time_ns=_PROCESSING_TIME)


def test_unqualified_coverage_is_never_promoted_by_replay(tmp_path):
    path, receipt = _fixture(tmp_path, _header() + _record())
    unverified = replace(receipt, coverage_verified=False, evidence_sha256=None, kernel_drops=None)
    assert len(read_pcap(path, unverified, processing_time_ns=_PROCESSING_TIME)) == 1
    assert not unverified.qualified


@pytest.mark.parametrize("raw,reason", [
    (b"\x0a\x0d\x0d\x0a" + _header()[4:], "classic PCAP header"),
    (_header(linktype=101) + _record(), "Ethernet link type"),
    (_header(linktype=0x24000001) + _record(), "Ethernet link type"),
    (_header(snaplen=256) + _record(), "receipt format"),
    (_header() + _record(fraction=1_000_000_000), "timestamp fraction"),
    (_header() + _record(original=100), "truncated packet"),
    (_header() + _record(original=41), "PCAP record lengths"),
    (_header() + _record(captured=65536), "PCAP record lengths"),
    (_header() + b"short", "incomplete PCAP packet header"),
    (_header() + _record()[:-1], "incomplete PCAP packet payload"),
    (_header() + _record(packet=_PACKET[:12] + b"\x81\x00" + _PACKET[14:]), "untagged Ethernet"),
    (_header() + _record(packet=_PACKET[:23] + b"\x06" + _PACKET[24:]), "IPv4 ICMP"),
    (_header() + _record(packet=_PACKET[:16] + b"\x00\x40" + _PACKET[18:]), "invalid IPv4 or ICMP lengths"),
    (_header() + _record(packet=_PACKET[:20] + b"\x20\x00" + _PACKET[22:]), "fragmented"),
])
def test_invalid_format_or_packet_fails_closed(tmp_path, raw, reason):
    path, receipt = _fixture(tmp_path, raw)
    with pytest.raises(ValueError, match=reason):
        read_pcap(path, receipt, processing_time_ns=_PROCESSING_TIME)


def test_receipt_must_match_source_time_format_and_whole_record_sequence(tmp_path):
    path, receipt = _fixture(tmp_path, _header() + _record())
    for change, reason in [
        ({"source_sha256": "3" * 64}, "source SHA-256"),
        ({"coverage_end_ns": 5_000_000_000}, "outside receipt coverage"),
        ({"resolution_ns": 1000}, "receipt format"),
        ({"first_sequence": 1, "last_sequence": 1}, "outside receipt bounds"),
        ({"last_sequence": 1}, "sequence bounds"),
    ]:
        with pytest.raises(ValueError, match=reason):
            read_pcap(path, replace(receipt, **change), processing_time_ns=_PROCESSING_TIME)
    with pytest.raises(ValueError, match="processing timestamp"):
        read_pcap(path, receipt, processing_time_ns=True)


def test_file_record_and_path_bounds(tmp_path):
    path, receipt = _fixture(tmp_path, _header() + _record() * (MAX_RECORDS + 1), count=MAX_RECORDS + 1)
    with pytest.raises(ValueError, match="record limit"):
        read_pcap(path, receipt, processing_time_ns=0)
    with path.open("r+b") as source:
        source.truncate(MAX_SEGMENT_BYTES + 1)
    with pytest.raises(ValueError, match="byte limit"):
        read_pcap(path, receipt, processing_time_ns=0)
    symlink = tmp_path / "link.pcap"
    symlink.symlink_to(path)
    with pytest.raises(OSError):
        read_pcap(symlink, receipt, processing_time_ns=0)
    fifo = tmp_path / "pipe.pcap"
    os.mkfifo(fifo)
    with pytest.raises(ValueError, match="regular file"):
        read_pcap(fifo, receipt, processing_time_ns=0)


def test_bounded_receipt_json_rejects_duplicate_nonfinite_and_missing_version(tmp_path):
    _, receipt = _fixture(tmp_path, _header() + _record())
    path = tmp_path / "synthetic-receipt.json"
    fields = asdict(receipt)
    path.write_text(json.dumps(fields))
    assert read_receipt(path) == receipt
    path.write_text('{"schema":"B1_RECEIPT_V1","schema":"B1_RECEIPT_V1"}')
    with pytest.raises(ValueError, match="duplicate receipt field"):
        read_receipt(path)
    path.write_text('{"schema":"B1_RECEIPT_V1","snaplen":NaN}')
    with pytest.raises(ValueError, match="nonfinite"):
        read_receipt(path)
    fields.pop("schema")
    path.write_text(json.dumps(fields))
    with pytest.raises(ValueError, match="explicit B1 receipt schema"):
        read_receipt(path)
