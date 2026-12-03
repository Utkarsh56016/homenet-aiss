"""Bounded local PCAP normalization for feature-only B1 replay."""

from hashlib import sha256
from ipaddress import IPv4Address
import json
import os
from pathlib import Path
from stat import S_ISREG
from struct import Struct

from .b1_contract import (
    ETHERNET,
    ICMP,
    MAX_FRAME_LENGTH,
    MAX_TIME_NS,
    MIN_FRAME_LENGTH,
    PCAP_ORIGIN,
    RECEIPT_SCHEMA,
    Frame,
    Receipt,
)


MAX_SEGMENT_BYTES = 2 * 1024 * 1024
MAX_RECORDS = 4096
MAX_RECEIPT_BYTES = 8 * 1024
_NANOSECONDS = 1_000_000_000
_PCAP_MAGIC = {
    b"\xd4\xc3\xb2\xa1": ("<", 1000),
    b"\xa1\xb2\xc3\xd4": (">", 1000),
    b"\x4d\x3c\xb2\xa1": ("<", 1),
    b"\xa1\xb2\x3c\x4d": (">", 1),
}


def _read_regular(path: Path, limit: int) -> bytes:
    # Nonblocking open allows rejecting a FIFO without waiting for a writer.
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as source:
        metadata = os.fstat(source.fileno())
        if not S_ISREG(metadata.st_mode):
            raise ValueError("replay input must be a regular file")
        if metadata.st_size > limit:
            raise ValueError("replay input exceeds byte limit")
        data = source.read(limit + 1)
    if len(data) > limit:
        raise ValueError("replay input exceeds byte limit")
    return data


def _unique_keys(pairs: list[tuple[str, object]]) -> dict:
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("duplicate receipt field")
    return values


def _reject_constant(value: str) -> None:
    raise ValueError(f"nonfinite receipt value: {value}")


def read_receipt(path: Path) -> Receipt:
    """Read an external receipt claim without deriving coverage from traffic."""
    raw = _read_regular(path, MAX_RECEIPT_BYTES)
    try:
        record = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_keys, parse_constant=_reject_constant)
        if type(record) is not dict or record.get("schema") != RECEIPT_SCHEMA:
            raise ValueError("explicit B1 receipt schema required")
        return Receipt(**record)
    except (TypeError, RecursionError) as exc:
        raise ValueError("malformed coverage receipt") from exc


def _endpoints(packet: memoryview) -> tuple[str, str, str, str]:
    if packet[12:14] != b"\x08\x00" or packet[14] >> 4 != 4 or packet[23] != ICMP:
        raise ValueError("replay requires untagged Ethernet IPv4 ICMP")
    header_bytes = (packet[14] & 0x0F) * 4
    ipv4_bytes = int.from_bytes(packet[16:18], "big")
    if header_bytes < 20 or not header_bytes + 8 <= ipv4_bytes <= len(packet) - 14:
        raise ValueError("invalid IPv4 or ICMP lengths")
    # B1 uses packet-level attribution and has no IP reassembly state.
    if int.from_bytes(packet[20:22], "big") & 0xBFFF:
        raise ValueError("fragmented or malformed IPv4 packet")
    return (
        packet[6:12].hex(":"),
        packet[0:6].hex(":"),
        str(IPv4Address(bytes(packet[26:30]))),
        str(IPv4Address(bytes(packet[30:34]))),
    )


def read_pcap(path: Path, receipt: Receipt, *, processing_time_ns: int) -> tuple[Frame, ...]:
    """Normalize classic PCAP 2.4 records from one digest-checked byte snapshot.

    An external receipt must declare the covered interval. Its timestamp and
    loss claims are inputs to qualification, which PCAP bytes cannot prove.
    """
    if not isinstance(receipt, Receipt) or receipt.source_kind != "PCAP_REPLAY":
        raise ValueError("PCAP replay requires a PCAP_REPLAY receipt")
    if receipt.coverage_start_ns is None or receipt.coverage_end_ns is None:
        raise ValueError("PCAP replay requires externally declared coverage boundaries")
    if type(processing_time_ns) is not int or not 0 <= processing_time_ns <= MAX_TIME_NS:
        raise ValueError("invalid replay processing timestamp")

    raw = _read_regular(path, MAX_SEGMENT_BYTES)
    if sha256(raw).hexdigest() != receipt.source_sha256:
        raise ValueError("PCAP source SHA-256 differs from receipt")
    if len(raw) < 24 or raw[:4] not in _PCAP_MAGIC:
        raise ValueError("unsupported or incomplete classic PCAP header")
    byte_order, resolution = _PCAP_MAGIC[raw[:4]]
    major, minor, _, _, snaplen, link_type = Struct(byte_order + "HHIIII").unpack_from(raw, 4)
    if (major, minor) != (2, 4) or link_type != ETHERNET:
        raise ValueError("unsupported PCAP version or Ethernet link type")
    if (PCAP_ORIGIN, resolution, link_type, snaplen) != (
        receipt.timestamp_origin, receipt.resolution_ns, receipt.link_type, receipt.snaplen
    ):
        raise ValueError("PCAP header disagrees with receipt format")

    packet_header = Struct(byte_order + "IIII")
    frames: list[Frame] = []
    data = memoryview(raw)
    position = 24
    while position < len(data):
        if len(frames) == MAX_RECORDS:
            raise ValueError("PCAP record limit exceeded")
        if len(data) - position < packet_header.size:
            raise ValueError("incomplete PCAP packet header")
        seconds, fraction, captured, original = packet_header.unpack_from(data, position)
        position += packet_header.size
        if fraction >= _NANOSECONDS // resolution:
            raise ValueError("invalid PCAP timestamp fraction")
        if captured != original or not MIN_FRAME_LENGTH <= captured <= min(snaplen, MAX_FRAME_LENGTH):
            raise ValueError("invalid PCAP record lengths or truncated packet")
        end = position + captured
        if end > len(data):
            raise ValueError("incomplete PCAP packet payload")
        src_mac, dst_mac, src_ip, dst_ip = _endpoints(data[position:end])
        frame = Frame(
            *receipt.identity, len(frames), seconds * _NANOSECONDS + fraction * resolution,
            PCAP_ORIGIN, resolution, link_type, snaplen, captured, original, False,
            src_mac, dst_mac, src_ip, dst_ip, ICMP, processing_time_ns,
        )
        receipt.validate_frame(frame)
        frames.append(frame)
        position = end

    bounds = (0, len(frames) - 1) if frames else (None, None)
    if (receipt.first_sequence, receipt.last_sequence) != bounds:
        raise ValueError("PCAP record count disagrees with receipt sequence bounds")
    return tuple(frames)
