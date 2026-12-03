"""Immutable B1 inputs for scoped Ethernet IPv4 ICMP feature replay."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from ipaddress import IPv4Address
import json
import re


SCHEMA = "B_DEVICE_WINDOW_V1"
WINDOW_NS = 5_000_000_000
FRAME_SCHEMA = "B1_FRAME_V1"
RECEIPT_SCHEMA = "B1_RECEIPT_V1"
BINDING_SCHEMA = "B1_BINDING_V1"
ETHERNET = 1
ICMP = 1
MAX_SEQUENCE = (1 << 63) - 1
MAX_TIME_NS = (1 << 63) - 1
MIN_FRAME_LENGTH = 14 + 20 + 8
MAX_FRAME_LENGTH = 14 + 65535
MAX_SNAPLEN = (1 << 32) - 1
PCAP_ORIGIN = "PCAP_RECORD"
LIVE_ORIGIN = "KERNEL_CAPTURE"

_ORIGINS = {"PCAP_REPLAY": PCAP_ORIGIN, "LIVE_CAPTURE_EVENT": LIVE_ORIGIN}
_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_MAC = re.compile(r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}")


def canonical_bytes(value: object) -> bytes:
    """Encode JSON-shaped provenance with stable UTF-8 and no nonfinite values."""
    pending = [value]
    checked: set[int] = set()
    while pending:
        item = pending.pop()
        if not isinstance(item, (dict, list, tuple)) or id(item) in checked:
            continue
        checked.add(id(item))
        if isinstance(item, dict):
            if any(type(key) is not str for key in item):
                raise ValueError("canonical JSON keys must be strings")
            pending.extend(item.values())
        else:
            pending.extend(item)
    return json.dumps(
        value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def digest(value: object) -> str:
    return sha256(canonical_bytes(value)).hexdigest()


def _identifier(value: object, name: str) -> None:
    if type(value) is not str or _IDENTIFIER.fullmatch(value) is None:
        raise ValueError(f"invalid {name}")


def _hash(value: object, name: str) -> None:
    if type(value) is not str or _SHA256.fullmatch(value) is None:
        raise ValueError(f"invalid {name}")


def _integer(value: object, low: int, high: int, name: str) -> None:
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"invalid {name}")


def _endpoint(mac: str, ip: str) -> None:
    if type(mac) is not str or _MAC.fullmatch(mac) is None:
        raise ValueError("invalid canonical Ethernet address")
    if int(mac[:2], 16) & 1 or mac == "00:00:00:00:00:00":
        raise ValueError("endpoint requires a unicast Ethernet address")
    if type(ip) is not str:
        raise ValueError("endpoint requires a canonical IPv4 address")
    address = IPv4Address(ip)
    if address.is_multicast or address.is_unspecified or address == IPv4Address("255.255.255.255"):
        raise ValueError("endpoint requires a unicast IPv4 address")


def _interval(start: int | None, end: int | None, name: str) -> None:
    _integer(start, 0, MAX_TIME_NS, f"{name} start")
    _integer(end, 0, MAX_TIME_NS, f"{name} end")
    if start >= end:
        raise ValueError(f"invalid {name} interval")


def _format(record: Frame | Receipt) -> None:
    if (type(record.source_kind) is not str or record.source_kind not in _ORIGINS
            or record.timestamp_origin != _ORIGINS[record.source_kind]):
        raise ValueError("timestamp origin does not match source kind")
    for field in ("run_id", "stream_id", "segment_id"):
        _identifier(getattr(record, field), field)
    if type(record.resolution_ns) is not int or record.resolution_ns not in (1, 1000):
        raise ValueError("unsupported capture timestamp resolution")
    _integer(record.link_type, ETHERNET, ETHERNET, "Ethernet link type")
    _integer(record.snaplen, MIN_FRAME_LENGTH, MAX_SNAPLEN, "snaplen")


@dataclass(frozen=True, slots=True)
class Frame:
    source_kind: str
    run_id: str
    stream_id: str
    segment_id: str
    sequence: int
    event_time_ns: int
    timestamp_origin: str
    resolution_ns: int
    link_type: int
    snaplen: int
    captured_length: int
    original_length: int | None
    truncated: bool
    src_mac: str
    dst_mac: str
    src_ip: str
    dst_ip: str
    protocol: int
    processing_time_ns: int
    enqueue_monotonic_ns: int | None = None
    boot_id: str | None = None
    schema: str = FRAME_SCHEMA

    def __post_init__(self) -> None:
        if self.schema != FRAME_SCHEMA:
            raise ValueError("unsupported frame schema")
        _format(self)
        _integer(self.sequence, 0, MAX_SEQUENCE, "packet sequence")
        _integer(self.event_time_ns, 0, MAX_TIME_NS, "capture event time")
        _integer(self.processing_time_ns, 0, MAX_TIME_NS, "processing time")
        if self.event_time_ns % self.resolution_ns:
            raise ValueError("capture time is inconsistent with timestamp resolution")
        if self.source_kind == "LIVE_CAPTURE_EVENT":
            _integer(self.enqueue_monotonic_ns, 0, MAX_TIME_NS, "enqueue monotonic time")
            _identifier(self.boot_id, "capture boot identity")
            if self.processing_time_ns < self.event_time_ns:
                raise ValueError("live processing time predates capture event")
        elif self.enqueue_monotonic_ns is not None or self.boot_id is not None:
            raise ValueError("replay frame contains live clock metadata")

        _integer(self.captured_length, MIN_FRAME_LENGTH, min(self.snaplen, MAX_FRAME_LENGTH), "captured length")
        _integer(self.original_length, MIN_FRAME_LENGTH, MAX_FRAME_LENGTH, "original frame length")
        if self.truncated is not False or self.captured_length != self.original_length:
            raise ValueError("frame requires verified full capture")
        _integer(self.protocol, ICMP, ICMP, "IPv4 ICMP protocol")
        _endpoint(self.src_mac, self.src_ip)
        _endpoint(self.dst_mac, self.dst_ip)
        if self.src_ip == self.dst_ip or self.src_mac == self.dst_mac:
            raise ValueError("self-traffic is outside the approved endpoint pair")

    @property
    def identity(self) -> tuple[str, str, str, str, int]:
        return self.source_kind, self.run_id, self.stream_id, self.segment_id, self.sequence


@dataclass(frozen=True, slots=True)
class Receipt:
    """A caller-supplied coverage claim. Qualification still needs an independent verifier."""

    source_kind: str
    run_id: str
    stream_id: str
    segment_id: str
    source_sha256: str
    config_sha256: str
    topology_id: str
    coverage_start_ns: int | None
    coverage_end_ns: int | None
    first_sequence: int | None
    last_sequence: int | None
    timestamp_origin: str
    resolution_ns: int
    link_type: int
    snaplen: int
    kernel_drops: int | None
    queue_drops: int | None
    parse_errors: int | None
    clock_continuous: bool
    coverage_verified: bool
    evidence_sha256: str | None
    boot_id: str | None = None
    schema: str = RECEIPT_SCHEMA

    def __post_init__(self) -> None:
        if self.schema != RECEIPT_SCHEMA:
            raise ValueError("unsupported receipt schema")
        _format(self)
        _identifier(self.topology_id, "topology identity")
        _hash(self.source_sha256, "source SHA-256")
        _hash(self.config_sha256, "configuration SHA-256")
        if self.evidence_sha256 is not None:
            _hash(self.evidence_sha256, "coverage evidence SHA-256")
            if self.evidence_sha256 == self.source_sha256:
                raise ValueError("coverage evidence must be distinct from captured source")
        if self.coverage_start_ns is not None or self.coverage_end_ns is not None:
            _interval(self.coverage_start_ns, self.coverage_end_ns, "coverage")
        if self.first_sequence is not None or self.last_sequence is not None:
            _integer(self.first_sequence, 0, MAX_SEQUENCE, "first sequence")
            _integer(self.last_sequence, 0, MAX_SEQUENCE, "last sequence")
            if self.first_sequence > self.last_sequence:
                raise ValueError("inverted receipt sequence bounds")
        for field in ("kernel_drops", "queue_drops", "parse_errors"):
            count = getattr(self, field)
            if count is not None:
                _integer(count, 0, MAX_SEQUENCE, field)
        if type(self.clock_continuous) is not bool or type(self.coverage_verified) is not bool:
            raise ValueError("receipt coverage and clock flags must be booleans")
        if self.coverage_verified and (self.evidence_sha256 is None or self.coverage_start_ns is None):
            raise ValueError("verified coverage requires evidence digest and coverage interval")
        if self.source_kind == "LIVE_CAPTURE_EVENT":
            _identifier(self.boot_id, "capture boot identity")
        elif self.boot_id is not None:
            raise ValueError("replay receipt contains live clock metadata")

    @property
    def identity(self) -> tuple[str, str, str, str]:
        return self.source_kind, self.run_id, self.stream_id, self.segment_id

    @property
    def qualified(self) -> bool:
        """True for structurally consistent claims of loss-free, verified coverage."""
        return (
            self.coverage_verified
            and self.clock_continuous
            and self.kernel_drops == self.queue_drops == self.parse_errors == 0
        )

    def validate_frame(self, frame: Frame) -> None:
        if frame.identity[:-1] != self.identity:
            raise ValueError("frame identity differs from receipt")
        for field in ("timestamp_origin", "resolution_ns", "link_type", "snaplen", "boot_id"):
            if getattr(frame, field) != getattr(self, field):
                raise ValueError(f"frame {field} differs from receipt")
        if self.first_sequence is None or not self.first_sequence <= frame.sequence <= self.last_sequence:
            raise ValueError("frame sequence outside receipt bounds")
        if self.coverage_start_ns is not None and not (
            self.coverage_start_ns <= frame.event_time_ns < self.coverage_end_ns
        ):
            raise ValueError("frame capture time outside receipt coverage")


@dataclass(frozen=True, slots=True)
class Binding:
    device_id: str
    topology_id: str
    mac: str
    ip: str
    valid_from_ns: int
    valid_until_ns: int
    schema: str = BINDING_SCHEMA

    def __post_init__(self) -> None:
        if self.schema != BINDING_SCHEMA:
            raise ValueError("unsupported binding schema")
        _identifier(self.device_id, "device identity")
        _identifier(self.topology_id, "topology identity")
        _endpoint(self.mac, self.ip)
        _interval(self.valid_from_ns, self.valid_until_ns, "binding")
