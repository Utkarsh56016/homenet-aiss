"""Versioned B-LIVE0 evidence inputs for an offline qualification harness.

The records describe producer and observer claims. They authorize no capture
and carry no live-qualification result.
"""

from __future__ import annotations

from dataclasses import dataclass, fields
import re

from .b1_contract import (
    ICMP,
    MAX_FRAME_LENGTH,
    MAX_SEQUENCE,
    MAX_SNAPLEN,
    MAX_TIME_NS,
    MIN_FRAME_LENGTH,
    _endpoint,
    _hash,
    _identifier,
    _integer,
)

SCOPE_SCHEMA = "B_LIVE0_SCOPE_V1"
FRAME_SCHEMA = "B_LIVE0_FRAME_V1"
CLOCK_SCHEMA = "B_LIVE0_CLOCK_V1"
RECEIPT_SCHEMA = "B_LIVE0_RECEIPT_V1"

PURPOSES = ("TEST_ONLY", "OFFLINE_REVIEW")
TIMESTAMP_ORIGINS = (
    "KERNEL_HOST_UTC",
    "UNKNOWN",
    "PROCESSING_UTC",
    "B5_PROCESSING_TIME",
    "HARDWARE_UNSYNCED",
    "PCAP_RECORD",
)
INTERFACE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,14}")
COMMIT = re.compile(r"[0-9a-f]{40}")


def _fields(record: object, model: type, schema: str) -> dict:
    """Reject unversioned, incomplete and unexpected serialized fields."""
    names = {field.name for field in fields(model)}
    if type(record) is not dict or set(record) != names or record["schema"] != schema:
        raise ValueError(f"expected complete {schema} object")
    return dict(record)


@dataclass(frozen=True, slots=True)
class Scope:
    boot_id: str
    netns_inode: int
    ifindex: int
    interface: str
    backend: str
    timestamp_origin: str
    resolution_ns: int
    snaplen: int
    filter_sha256: str
    binding_sha256: str
    schema: str = SCOPE_SCHEMA

    def __post_init__(self) -> None:
        if self.schema != SCOPE_SCHEMA:
            raise ValueError("unsupported scope schema")
        _identifier(self.boot_id, "boot identity")
        _integer(self.netns_inode, 1, MAX_SEQUENCE, "network namespace inode")
        _integer(self.ifindex, 1, (1 << 31) - 1, "interface index")
        if type(self.interface) is not str or not INTERFACE.fullmatch(self.interface):
            raise ValueError("invalid capture interface")
        _identifier(self.backend, "capture backend")
        if self.timestamp_origin not in TIMESTAMP_ORIGINS:
            raise ValueError("unsupported timestamp origin")
        if type(self.resolution_ns) is not int or self.resolution_ns not in (1, 1000):
            raise ValueError("unsupported timestamp resolution")
        _integer(self.snaplen, MIN_FRAME_LENGTH, MAX_SNAPLEN, "Ethernet snaplen")
        _hash(self.filter_sha256, "capture filter digest")
        _hash(self.binding_sha256, "device binding digest")

    @classmethod
    def from_mapping(cls, record: object) -> Scope:
        return cls(**_fields(record, cls, SCOPE_SCHEMA))


@dataclass(frozen=True, slots=True)
class Frame:
    ordinal: int
    event_time_ns: int
    enqueue_monotonic_ns: int
    captured_length: int
    original_length: int | None
    src_mac: str
    dst_mac: str
    src_ip: str
    dst_ip: str
    protocol: int = ICMP
    schema: str = FRAME_SCHEMA
    frame_sha256: str | None = None

    def __post_init__(self) -> None:
        if self.schema != FRAME_SCHEMA:
            raise ValueError("unsupported frame schema")
        _integer(self.ordinal, 0, MAX_SEQUENCE, "pre-queue frame ordinal")
        _integer(self.event_time_ns, 0, MAX_TIME_NS, "capture timestamp")
        _integer(self.enqueue_monotonic_ns, 0, MAX_TIME_NS, "enqueue monotonic timestamp")
        # A short or unknown-length record remains observable as disqualifying evidence.
        _integer(self.captured_length, 1, MAX_FRAME_LENGTH, "captured Ethernet length")
        if self.original_length is not None:
            _integer(self.original_length, max(MIN_FRAME_LENGTH, self.captured_length),
                     MAX_FRAME_LENGTH, "original Ethernet length")
        _integer(self.protocol, ICMP, ICMP, "IPv4 ICMP protocol")
        _endpoint(self.src_mac, self.src_ip)
        _endpoint(self.dst_mac, self.dst_ip)
        if self.src_mac == self.dst_mac or self.src_ip == self.dst_ip:
            raise ValueError("source and destination must be distinct endpoints")
        if self.frame_sha256 is not None:
            _hash(self.frame_sha256, "captured frame digest")

    @classmethod
    def from_mapping(cls, record: object) -> Frame:
        return cls(**_fields(record, cls, FRAME_SCHEMA))


@dataclass(frozen=True, slots=True)
class ClockSample:
    utc_ns: int
    monotonic_ns: int
    boottime_ns: int
    schema: str = CLOCK_SCHEMA

    def __post_init__(self) -> None:
        if self.schema != CLOCK_SCHEMA:
            raise ValueError("unsupported clock schema")
        _integer(self.utc_ns, 0, MAX_TIME_NS, "wall clock sample")
        _integer(self.monotonic_ns, 0, MAX_TIME_NS, "monotonic clock sample")
        _integer(self.boottime_ns, self.monotonic_ns, MAX_TIME_NS, "boot clock sample")

    @classmethod
    def from_mapping(cls, record: object) -> ClockSample:
        return cls(**_fields(record, cls, CLOCK_SCHEMA))


@dataclass(frozen=True, slots=True)
class Receipt:
    """Evidence declarations to compare against an independent offline source."""

    segment_id: str
    scope: Scope
    pcap_sha256: str
    code_commit: str
    ready: ClockSample | None
    stopped: ClockSample | None
    kernel_drops: int | None
    queue_drops: int | None
    parser_drops: int | None
    submitted_count: int | None
    purpose: str = "TEST_ONLY"
    schema: str = RECEIPT_SCHEMA

    def __post_init__(self) -> None:
        if self.schema != RECEIPT_SCHEMA or self.purpose not in PURPOSES:
            raise ValueError("only B-LIVE0 test or offline-review evidence is supported")
        _identifier(self.segment_id, "capture segment identifier")
        if type(self.scope) is not Scope:
            raise ValueError("capture scope required")
        _hash(self.pcap_sha256, "reference PCAP digest")
        if type(self.code_commit) is not str or not COMMIT.fullmatch(self.code_commit):
            raise ValueError("invalid source code commit")
        if any(sample is not None and type(sample) is not ClockSample
               for sample in (self.ready, self.stopped)):
            raise ValueError("invalid socket boundary sample")
        for field in ("kernel_drops", "queue_drops", "parser_drops", "submitted_count"):
            value = getattr(self, field)
            if value is not None:
                _integer(value, 0, MAX_SEQUENCE, field)

    @classmethod
    def from_mapping(cls, record: object) -> Receipt:
        values = _fields(record, cls, RECEIPT_SCHEMA)
        values["scope"] = Scope.from_mapping(values["scope"])
        for name in ("ready", "stopped"):
            if values[name] is not None:
                values[name] = ClockSample.from_mapping(values[name])
        return cls(**values)
