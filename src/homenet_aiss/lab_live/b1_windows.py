"""Bounded, feature-only aggregation of one sealed B1 capture segment."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass, field
import hashlib
import heapq
from itertools import islice
import math
import struct
from typing import Iterable

from homenet_aiss.lab_live.b1_contract import Binding, Frame, Receipt, SCHEMA, WINDOW_NS, digest

FEATURE_NAMES = ("packet_count", "egress_fraction", "captured_frame_mean_bytes")
MAX_BINDINGS = 16
MAX_FRAME_RECORDS = 4096
MAX_REORDER_RECORDS = 1024
REORDER_NS = 250_000_000
MAX_SEGMENT_BINS = 128
FEATURE_SHA256 = digest(
    {
        "schema": SCHEMA,
        "ordered_features": FEATURE_NAMES,
        "window_ns": WINDOW_NS,
        "vector_encoding": "finite little-endian float64; signed zero normalized",
        "eligible_input": "fully covered, complete IPv4 ICMP Ethernet frames between approved endpoints",
    }
)


@dataclass
class _Bin:
    count: int = 0
    sent: int = 0
    size: int = 0
    ordinals: list[int] = field(default_factory=list)
    packet_digests: list[str] = field(default_factory=list)

    def observe(self, frame: Frame, frame_digest: str, *, egress: bool) -> None:
        self.count += 1
        self.sent += int(egress)
        self.size += frame.captured_length
        self.ordinals.append(frame.sequence)
        self.packet_digests.append(frame_digest)

    def features(self) -> list[float]:
        return [float(self.count), self.sent / self.count, self.size / self.count]


def _bin_start(event_time_ns: int) -> int:
    return event_time_ns // WINDOW_NS * WINDOW_NS


def vector_sha256(features: Iterable[float]) -> str:
    """Hash the three ordered finite float64s using the B0 wire contract."""
    values = tuple(islice(features, len(FEATURE_NAMES) + 1))
    try:
        if len(values) != len(FEATURE_NAMES) or any(
            type(value) not in (int, float) or not math.isfinite(value) for value in values
        ):
            raise ValueError("invalid feature vector")
        payload = struct.pack("<3d", *(value if value else 0.0 for value in values))
    except (OverflowError, struct.error) as error:
        raise ValueError("invalid feature vector") from error
    return hashlib.sha256(payload).hexdigest()


def _binding_index(bindings: Iterable[Binding], topology_id: str) -> dict[tuple[str, str], Binding]:
    bindings = tuple(islice(bindings, MAX_BINDINGS + 1))
    if not 2 <= len(bindings) <= MAX_BINDINGS:
        raise ValueError("binding capacity or minimum approved endpoint count violated")
    if any(not isinstance(binding, Binding) or binding.topology_id != topology_id for binding in bindings):
        raise ValueError("binding does not match capture topology")
    for name in ("device_id", "mac", "ip"):
        if len({getattr(binding, name) for binding in bindings}) != len(bindings):
            raise ValueError("ambiguous device binding")
    return {(binding.mac, binding.ip): binding for binding in bindings}


def aggregate(frames: Iterable[Frame], receipt: Receipt, bindings: Iterable[Binding]) -> tuple[dict, ...]:
    """Return audited feature, empty and exclusion rows without scoring or writing input."""
    if not isinstance(receipt, Receipt):
        raise ValueError("explicit capture receipt required")
    endpoints = _binding_index(bindings, receipt.topology_id)
    start, end = receipt.coverage_start_ns, receipt.coverage_end_ns
    if start is None or end is None or start >= end:
        raise ValueError("capture receipt lacks a usable interval")
    bins = range(_bin_start(start), _bin_start(end - 1) + WINDOW_NS, WINDOW_NS)
    if len(bins) > MAX_SEGMENT_BINS:
        raise ValueError("capture segment exceeds window capacity")

    # The heap emits in event order; only the current bin per device is mutable.
    queue: list[tuple[int, int, Frame, str]] = []
    seen: dict[int, str] = {}
    completed: dict[tuple[int, str], _Bin] = {}
    active: dict[str, _Bin] = defaultdict(_Bin)
    active_start = None
    excluded: dict[int, set[str]] = {}
    maximum = -1

    def exclude(bin_start: int, reason: str) -> None:
        excluded.setdefault(bin_start, set()).add(reason)

    def emit(frame: Frame, frame_digest: str) -> None:
        nonlocal active_start
        bin_start = _bin_start(frame.event_time_ns)
        if active_start is not None and bin_start != active_start:
            completed.update({(active_start, device): value for device, value in active.items()})
            active.clear()
        active_start = bin_start
        src = endpoints.get((frame.src_mac, frame.src_ip))
        dst = endpoints.get((frame.dst_mac, frame.dst_ip))
        if src is None or dst is None or src == dst:
            exclude(bin_start, "UNAPPROVED_ENDPOINT")
            return
        if any(not binding.valid_from_ns <= frame.event_time_ns < binding.valid_until_ns for binding in (src, dst)):
            exclude(bin_start, "BINDING_OUTSIDE_VALIDITY")
            return
        if frame.truncated or frame.original_length is None or frame.original_length != frame.captured_length:
            exclude(bin_start, "INCOMPLETE_FRAME")
            return
        for binding, egress in ((src, True), (dst, False)):
            active[binding.device_id].observe(frame, frame_digest, egress=egress)

    segment_faults: set[str] = set()
    if not receipt.qualified:
        segment_faults.add("UNQUALIFIED_COVERAGE")
    for index, frame in enumerate(frames):
        if index >= MAX_FRAME_RECORDS:
            raise ValueError("capture segment exceeds input record capacity")
        if not isinstance(frame, Frame):
            raise ValueError("invalid capture frame")
        receipt.validate_frame(frame)
        capture_fields = asdict(frame)
        # An identical source replay can run at a different processing time.
        capture_fields.pop("processing_time_ns")
        frame_digest = digest(capture_fields)
        previous = seen.get(frame.sequence)
        if previous is not None:
            if previous != frame_digest:
                raise ValueError("source sequence reused with different frame content")
            continue
        seen[frame.sequence] = frame_digest
        bin_start = _bin_start(frame.event_time_ns)
        if maximum >= 0 and frame.event_time_ns < maximum - REORDER_NS:
            exclude(bin_start, "LATE_FRAME")
            continue
        maximum = max(maximum, frame.event_time_ns)
        while queue and queue[0][0] < maximum - REORDER_NS:
            _, _, pending, pending_digest = heapq.heappop(queue)
            emit(pending, pending_digest)
        if len(queue) == MAX_REORDER_RECORDS:
            exclude(bin_start, "REORDER_BUFFER_FULL")
            continue
        heapq.heappush(queue, (frame.event_time_ns, frame.sequence, frame, frame_digest))
    while queue:
        _, _, pending, pending_digest = heapq.heappop(queue)
        emit(pending, pending_digest)
    if active_start is not None:
        completed.update({(active_start, device): value for device, value in active.items()})
    if receipt.first_sequence is None:
        if seen:
            segment_faults.add("SEQUENCE_COVERAGE_MISMATCH")
    elif len(seen) != receipt.last_sequence - receipt.first_sequence + 1:
        segment_faults.add("SEQUENCE_GAP")

    capture_receipt_sha = digest(asdict(receipt))
    rows = []
    ordered_bindings = sorted(endpoints.values(), key=lambda entry: entry.device_id)
    for bin_start in bins:
        bin_end = bin_start + WINDOW_NS
        for binding in ordered_bindings:
            reasons = segment_faults | excluded.get(bin_start, set())
            if not start <= bin_start < bin_end <= end:
                reasons.add("PARTIAL_WINDOW")
            if not binding.valid_from_ns <= bin_start < bin_end <= binding.valid_until_ns:
                reasons.add("BINDING_OUTSIDE_VALIDITY")
            stats = completed.get((bin_start, binding.device_id), _Bin())
            status = "INELIGIBLE" if reasons else ("ELIGIBLE" if stats.count else "EMPTY")
            features = stats.features() if status == "ELIGIBLE" else None
            provenance = {
                "source_sha256": receipt.source_sha256,
                "capture_receipt_sha256": capture_receipt_sha,
                "coverage_evidence_sha256": receipt.evidence_sha256,
                "config_sha256": receipt.config_sha256,
                "binding_sha256": digest(asdict(binding)),
                "feature_schema_sha256": FEATURE_SHA256,
                "packet_ordinals": stats.ordinals,
                "ordered_packets_sha256": digest(stats.packet_digests),
            }
            key = {
                "schema": SCHEMA,
                "config_sha256": receipt.config_sha256,
                "source_kind": receipt.source_kind,
                "run_id": receipt.run_id,
                "stream_id": receipt.stream_id,
                "segment_id": receipt.segment_id,
                "device_id": binding.device_id,
                "binding_sha256": provenance["binding_sha256"],
                "window_start_ns": bin_start,
            }
            rows.append(
                {
                    **key,
                    "window_id": digest(key),
                    "window_end_ns": bin_end,
                    "status": status,
                    "reason": sorted(reasons),
                    "feature_names": list(FEATURE_NAMES),
                    "features": features,
                    "vector_sha256": vector_sha256(features) if features is not None else None,
                    "packet_count": stats.count,
                    "egress_count": stats.sent,
                    "captured_frame_bytes": stats.size,
                    "provenance": provenance,
                }
            )
    return tuple(rows)
