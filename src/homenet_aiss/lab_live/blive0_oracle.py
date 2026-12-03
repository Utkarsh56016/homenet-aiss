"""Independent, offline B-LIVE0 fixture comparison for proposed capture evidence."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from struct import unpack_from

from scapy.layers.inet import IP
from scapy.layers.l2 import Ether
from scapy.utils import RawPcapReader

from .b1_contract import Binding, WINDOW_NS, digest
from .blive0_contract import Frame, Receipt

MAX_CAPTURE_BYTES = 2 * 1024 * 1024
MAX_RECORDS = 4096
MAX_REFERENCE_FRAME_BYTES = 65535  # Scapy's public raw-PCAP iterator limit.
MAX_WINDOWS = 128
CLOCK_TOLERANCE_NS = 1_000_000
NS_PER_SECOND = 1_000_000_000
_MAGIC = {bytes.fromhex(magic) for magic in ("d4c3b2a1", "a1b2c3d4", "4d3cb2a1", "a1b23c4d")}


@dataclass(frozen=True, slots=True)
class _ReferencePacket:
    event_time_ns: int
    captured_length: int
    original_length: int
    source: tuple[str, str]
    destination: tuple[str, str]
    protocol: int
    frame_sha256: str


def _reference(pcap: bytes) -> tuple[int, int, tuple[_ReferencePacket, ...]]:
    """Decode a classic PCAP with Scapy and require complete Ethernet records."""
    if type(pcap) is not bytes or not 24 <= len(pcap) <= MAX_CAPTURE_BYTES or pcap[:4] not in _MAGIC:
        raise ValueError("invalid or oversized classic PCAP")
    packets = []
    stream = BytesIO(pcap)
    with RawPcapReader(stream) as reader:
        if unpack_from(reader.endian + "HH", pcap, 4) != (2, 4):
            raise ValueError("reference PCAP version must be 2.4")
        if reader.linktype != 1 or reader.snaplen < 42:
            raise ValueError("reference requires Ethernet and a valid snaplen")
        resolution = 1 if reader.nano else 1000
        while stream.tell() < len(pcap):
            if len(packets) >= MAX_RECORDS:
                raise ValueError("reference packet capacity exceeded")
            position = stream.tell()
            try:
                raw, metadata = next(reader)
            except StopIteration as error:
                raise ValueError("incomplete reference PCAP record header") from error
            captured, original = metadata.caplen, metadata.wirelen
            if captured > MAX_REFERENCE_FRAME_BYTES:
                raise ValueError("reference frame exceeds iterator byte limit")
            if len(raw) != captured or stream.tell() != position + 16 + captured:
                raise ValueError("incomplete reference PCAP record payload")
            if not 42 <= captured <= reader.snaplen or captured != original:
                raise ValueError("truncated or invalid reference frame lengths")
            if not 0 <= metadata.usec < NS_PER_SECOND // resolution:
                raise ValueError("invalid reference timestamp fraction")
            frame = Ether(raw[:14])
            header_length = (raw[14] & 15) * 4
            if frame.type != 0x0800 or raw[14] >> 4 != 4 or not 20 <= header_length <= captured - 22:
                raise ValueError("reference requires complete non-fragmented Ethernet IPv4 ICMP")
            # Parse only the IPv4 header. ICMP payloads can embed nested packets.
            ip = IP(raw[14:14 + header_length])
            if (
                ip.proto != 1 or not header_length + 8 <= ip.len <= captured - 14
                or ip.frag or int(ip.flags) & 5
            ):
                raise ValueError("reference requires complete non-fragmented Ethernet IPv4 ICMP")
            packets.append(_ReferencePacket(
                metadata.sec * NS_PER_SECOND + metadata.usec * resolution, captured, original,
                (frame.src, ip.src), (frame.dst, ip.dst), ip.proto, sha256(raw).hexdigest(),
            ))
    return resolution, reader.snaplen, tuple(packets)


def _scope_bindings(bindings: tuple[Binding, ...], receipt: Receipt) -> dict[tuple[str, str], Binding]:
    if type(bindings) is not tuple or len(bindings) != 2 or any(not isinstance(b, Binding) for b in bindings):
        raise ValueError("exactly two explicit approved endpoints required")
    if len({binding.topology_id for binding in bindings}) != 1 or any(
        len({getattr(binding, field) for binding in bindings}) != 2 for field in ("device_id", "mac", "ip")
    ):
        raise ValueError("ambiguous approved endpoint binding")
    ordered = sorted(bindings, key=lambda binding: binding.device_id)
    if digest([asdict(binding) for binding in ordered]) != receipt.scope.binding_sha256:
        raise ValueError("binding digest differs from capture scope")
    return {(binding.mac, binding.ip): binding for binding in bindings}


def _coverage(receipt: Receipt, previous: Receipt | None, reasons: set[str]) -> dict:
    # Endpoint samples cannot exclude a transient step or suspend between samples.
    result = {"ready_utc_ns": None, "stop_utc_ns": None, "preceding_gap_ns": None,
              "clock_tolerance_ns": CLOCK_TOLERANCE_NS, "wall_minus_monotonic_delta_ns": None,
              "boottime_minus_monotonic_delta_ns": None}
    ready, stopped = receipt.ready, receipt.stopped
    if ready is None or stopped is None:
        reasons.add("SOCKET_COVERAGE_MISSING")
    else:
        result.update(ready_utc_ns=ready.utc_ns, stop_utc_ns=stopped.utc_ns)
        mono_delta = stopped.monotonic_ns - ready.monotonic_ns
        utc_delta = stopped.utc_ns - ready.utc_ns
        boot_delta = stopped.boottime_ns - ready.boottime_ns
        result.update(wall_minus_monotonic_delta_ns=utc_delta - mono_delta,
                      boottime_minus_monotonic_delta_ns=boot_delta - mono_delta)
        if min(mono_delta, utc_delta, boot_delta) <= 0:
            reasons.add("INVALID_SOCKET_INTERVAL")
        if abs(utc_delta - mono_delta) > CLOCK_TOLERANCE_NS:
            reasons.add("CLOCK_STEP_OR_DRIFT")
        if (min(ready.boottime_ns - ready.monotonic_ns, stopped.boottime_ns - stopped.monotonic_ns) < 0
                or abs(boot_delta - mono_delta) > CLOCK_TOLERANCE_NS):
            reasons.add("SUSPEND_OR_CLOCK_DOMAIN_CHANGE")
    if previous is not None:
        if previous.purpose != receipt.purpose or previous.scope != receipt.scope or previous.code_commit != receipt.code_commit:
            reasons.add("CAPTURE_SCOPE_CHANGED")
        if previous.segment_id == receipt.segment_id:
            reasons.add("SEGMENT_ID_REUSED")
        previous_reasons: set[str] = set()
        _coverage(previous, None, previous_reasons)
        reasons.update(f"PREVIOUS_{reason}" for reason in previous_reasons)
        if previous.stopped is None or previous.ready is None or ready is None:
            reasons.add("PREVIOUS_COVERAGE_MISSING")
        else:
            gap = ready.utc_ns - previous.stopped.utc_ns
            result["preceding_gap_ns"] = gap
            mono_gap = ready.monotonic_ns - previous.stopped.monotonic_ns
            boot_gap = ready.boottime_ns - previous.stopped.boottime_ns
            if gap < 0 or mono_gap < 0 or boot_gap < 0:
                reasons.add("ROTATION_OVERLAP_OR_REVERSED_CLOCK")
            if abs(gap - mono_gap) > CLOCK_TOLERANCE_NS:
                reasons.add("ROTATION_CLOCK_STEP_OR_DRIFT")
            if abs(boot_gap - mono_gap) > CLOCK_TOLERANCE_NS:
                reasons.add("ROTATION_SUSPEND_OR_CLOCK_CHANGE")
    return result


def _windows(coverage: dict, frames: tuple[Frame, ...], reasons: set[str]) -> list[dict]:
    start, stop = coverage["ready_utc_ns"], coverage["stop_utc_ns"]
    if start is None or stop is None or start >= stop:
        return []
    starts = range(start // WINDOW_NS * WINDOW_NS, stop, WINDOW_NS)
    if len(starts) > MAX_WINDOWS:
        reasons.add("WINDOW_CAPACITY_EXCEEDED")
        return []
    counts = Counter(frame.event_time_ns // WINDOW_NS * WINDOW_NS for frame in frames)
    shared_start, shared_stop = coverage["shared_start_utc_ns"], coverage["shared_stop_utc_ns"]
    windows = []
    for left in starts:
        right = left + WINDOW_NS
        window_reasons = reasons.copy()
        if start > left or right > stop:
            window_reasons.add("PARTIAL_SOCKET_COVERAGE")
        if shared_start is None or shared_stop is None or not shared_start <= left < right <= shared_stop:
            window_reasons.add("PARTIAL_SHARED_COVERAGE")
        count = counts[left]
        status = "INELIGIBLE" if window_reasons else ("FIXTURE_OBSERVED" if count else "FIXTURE_EMPTY")
        windows.append({"start_utc_ns": left, "end_utc_ns": right, "observations": count,
                        "status": status, "reasons": sorted(window_reasons)})
    return windows


def _loss(receipt: Receipt, reasons: set[str], *, prefix: str = "") -> dict:
    result = {}
    for name, count in (("kernel", receipt.kernel_drops), ("queue", receipt.queue_drops),
                        ("parser", receipt.parser_drops)):
        result[name] = {"status": "UNKNOWN" if count is None else "FIXTURE_REPORTED", "count": count}
        if count is None:
            reasons.add(f"{prefix}{name.upper()}_LOSS_UNKNOWN")
        elif count:
            reasons.add(f"{prefix}{name.upper()}_LOSS_REPORTED")
    return result


def _compare(
    pcap: bytes,
    frames: tuple[Frame, ...],
    receipt: Receipt,
    bindings: tuple[Binding, ...],
    *,
    reference_receipt: Receipt | None = None,
    previous: Receipt | None = None,
    expected_purpose: str,
) -> dict:
    """Compare an independently supplied PCAP and proposed event/coverage metadata.

    FIXTURE_PASS describes consistency only. This offline path cannot authenticate
    capture origin, packet loss, observations outside the tap or live qualification.
    """
    if not isinstance(receipt, Receipt) or receipt.purpose != expected_purpose:
        if expected_purpose == "TEST_ONLY":
            raise ValueError("qualification harness requires an explicit TEST_ONLY receipt")
        raise ValueError(f"comparison requires an explicit {expected_purpose} receipt")
    if previous is not None and not isinstance(previous, Receipt):
        raise ValueError("previous receipt must use the capture contract")
    if reference_receipt is not None and (not isinstance(reference_receipt, Receipt)
                                          or reference_receipt.purpose != expected_purpose):
        raise ValueError(f"reference receipt must use the {expected_purpose} capture contract")
    if type(frames) is not tuple or len(frames) > MAX_RECORDS or any(not isinstance(item, Frame) for item in frames):
        raise ValueError("bounded tuple of capture frames required")
    resolution, snaplen, reference = _reference(pcap)
    pcap_hash = sha256(pcap).hexdigest()
    endpoints = _scope_bindings(bindings, receipt)
    reasons: set[str] = set()
    coverage = _coverage(receipt, previous, reasons)
    coverage.update(shared_start_utc_ns=None, shared_stop_utc_ns=None)
    reference_loss = reference_coverage = None
    if reference_receipt is None:
        reasons.add("REFERENCE_RECEIPT_MISSING")
    else:
        if reference_receipt.pcap_sha256 != pcap_hash:
            reasons.add("REFERENCE_RECEIPT_HASH_MISMATCH")
        if reference_receipt.submitted_count != len(reference):
            reasons.add("REFERENCE_SUBMISSION_COUNT_MISMATCH")
        same_tap_fields = ("boot_id", "netns_inode", "ifindex", "interface", "filter_sha256", "binding_sha256")
        if any(getattr(receipt.scope, name) != getattr(reference_receipt.scope, name) for name in same_tap_fields):
            reasons.add("REFERENCE_TAP_MISMATCH")
        if reference_receipt.scope.backend == receipt.scope.backend:
            reasons.add("REFERENCE_BACKEND_NOT_DISTINCT")
        if (reference_receipt.scope.timestamp_origin, reference_receipt.scope.resolution_ns,
            reference_receipt.scope.snaplen) != ("KERNEL_HOST_UTC", resolution, snaplen):
            reasons.add("REFERENCE_FORMAT_MISMATCH")
        reference_loss = _loss(reference_receipt, reasons, prefix="REFERENCE_")
        reference_reasons = set()
        reference_coverage = _coverage(reference_receipt, None, reference_reasons)
        reasons.update(f"REFERENCE_{reason}" for reason in reference_reasons)
        if all(bound is not None for bound in (receipt.ready, receipt.stopped,
                                               reference_receipt.ready, reference_receipt.stopped)):
            for candidate_sample, reference_sample in ((receipt.ready, reference_receipt.ready),
                                                       (receipt.stopped, reference_receipt.stopped)):
                mono_delta = candidate_sample.monotonic_ns - reference_sample.monotonic_ns
                utc_delta = candidate_sample.utc_ns - reference_sample.utc_ns
                boot_delta = candidate_sample.boottime_ns - reference_sample.boottime_ns
                if abs(utc_delta - mono_delta) > CLOCK_TOLERANCE_NS or abs(boot_delta - mono_delta) > CLOCK_TOLERANCE_NS:
                    reasons.add("PAIRED_CLOCKS_DISAGREE")
            shared_start = max(receipt.ready.utc_ns, reference_receipt.ready.utc_ns)
            shared_stop = min(receipt.stopped.utc_ns, reference_receipt.stopped.utc_ns)
            coverage.update(shared_start_utc_ns=shared_start, shared_stop_utc_ns=shared_stop)
            first_full = ((shared_start + WINDOW_NS - 1) // WINDOW_NS) * WINDOW_NS
            if shared_stop < first_full + WINDOW_NS:
                reasons.add("NO_FULLY_SHARED_WINDOW")
            if any(not shared_start <= item.event_time_ns < shared_stop for item in (*frames, *reference)):
                reasons.add("PACKET_OUTSIDE_SHARED_COVERAGE")
    if reference and previous is not None and previous.pcap_sha256 == pcap_hash:
        reasons.add("PREVIOUS_PCAP_REUSED")
    if pcap_hash != receipt.pcap_sha256:
        reasons.add("PCAP_HASH_MISMATCH")
    if snaplen != receipt.scope.snaplen:
        reasons.add("SNAPLEN_MISMATCH")
    if receipt.scope.timestamp_origin != "KERNEL_HOST_UTC":
        reasons.add("UNAPPROVED_TIMESTAMP_ORIGIN")
    loss = _loss(receipt, reasons)
    if receipt.submitted_count != len(frames) or any(frame.ordinal != i for i, frame in enumerate(frames)):
        reasons.add("ORDINAL_OR_SUBMISSION_MISMATCH")
    if len(reference) != len(frames):
        reasons.add("PACKET_COUNT_MISMATCH")

    timestamp_bound = max(resolution, receipt.scope.resolution_ns)
    maximum_delta = None
    mismatch = Counter({"packet_identity": 0, "frame_digest": 0, "length": 0, "timestamp": 0, "window": 0})
    reference_directions: Counter[str] = Counter()
    observed_directions: Counter[str] = Counter()
    ready, stopped = receipt.ready, receipt.stopped
    last_enqueue = None
    for frame in frames:
        src, dst = (frame.src_mac, frame.src_ip), (frame.dst_mac, frame.dst_ip)
        if frame.event_time_ns % receipt.scope.resolution_ns:
            reasons.add("TIMESTAMP_RESOLUTION_MISMATCH")
        if frame.frame_sha256 is None:
            reasons.add("OBSERVED_FRAME_DIGEST_MISSING")
        if (frame.captured_length != frame.original_length
                or frame.captured_length > receipt.scope.snaplen):
            reasons.add("OBSERVED_TRUNCATION_OR_LENGTH_ERROR")
        if last_enqueue is not None and frame.enqueue_monotonic_ns < last_enqueue:
            reasons.add("ENQUEUE_CLOCK_REVERSED")
        last_enqueue = frame.enqueue_monotonic_ns
        if ready is not None and stopped is not None:
            if not (ready.utc_ns <= frame.event_time_ns < stopped.utc_ns
                    and ready.monotonic_ns <= frame.enqueue_monotonic_ns < stopped.monotonic_ns):
                reasons.add("OBSERVATION_OUTSIDE_SOCKET_COVERAGE")
            wall_at_enqueue = ready.utc_ns + frame.enqueue_monotonic_ns - ready.monotonic_ns
            if frame.event_time_ns - wall_at_enqueue > CLOCK_TOLERANCE_NS:
                reasons.add("EVENT_AFTER_ENQUEUE")
        source, destination = endpoints.get(src), endpoints.get(dst)
        if source is None or destination is None or source == destination or any(
            not b.valid_from_ns <= frame.event_time_ns < b.valid_until_ns for b in (source, destination)
        ):
            reasons.add("UNBOUND_OR_EXPIRED_OBSERVED_ENDPOINT")
        else:
            observed_directions[f"{source.device_id}->{destination.device_id}"] += 1

    for packet in reference:
        source, destination = endpoints.get(packet.source), endpoints.get(packet.destination)
        if source is None or destination is None or source == destination or any(
            not b.valid_from_ns <= packet.event_time_ns < b.valid_until_ns for b in (source, destination)
        ):
            reasons.add("UNBOUND_OR_EXPIRED_REFERENCE_ENDPOINT")
        else:
            reference_directions[f"{source.device_id}->{destination.device_id}"] += 1
        if ready is not None and stopped is not None and not ready.utc_ns <= packet.event_time_ns < stopped.utc_ns:
            reasons.add("REFERENCE_OUTSIDE_SOCKET_COVERAGE")

    for packet, frame in zip(reference, frames):
        src, dst = (frame.src_mac, frame.src_ip), (frame.dst_mac, frame.dst_ip)
        mismatch["packet_identity"] += (packet.source, packet.destination, packet.protocol) != (src, dst, frame.protocol)
        mismatch["frame_digest"] += packet.frame_sha256 != frame.frame_sha256
        mismatch["length"] += (packet.captured_length, packet.original_length) != (
            frame.captured_length, frame.original_length
        )
        delta = abs(packet.event_time_ns - frame.event_time_ns)
        maximum_delta = delta if maximum_delta is None else max(maximum_delta, delta)
        mismatch["timestamp"] += delta > timestamp_bound
        mismatch["window"] += packet.event_time_ns // WINDOW_NS != frame.event_time_ns // WINDOW_NS
    reasons.update(f"{name.upper()}_PARITY_MISMATCH" for name, count in mismatch.items() if count)
    if ready is not None and stopped is not None and any(
        not b.valid_from_ns <= ready.utc_ns < stopped.utc_ns <= b.valid_until_ns for b in bindings
    ):
        reasons.add("BINDING_DOES_NOT_COVER_SOCKET_INTERVAL")
    windows = _windows(coverage, frames, reasons)
    return {
        "schema": "B_LIVE0_QUALIFICATION_REPORT_V1",
        "status": "INELIGIBLE" if reasons else "FIXTURE_PASS",
        "purpose": "TEST_ONLY",
        "live_source_qualification": "NOT_ESTABLISHED",
        "reasons": sorted(reasons),
        "provenance": {"pcap_sha256": pcap_hash, "receipt_sha256": digest(asdict(receipt)),
                       "observations_sha256": digest([asdict(frame) for frame in frames]),
                       "reference_receipt_sha256": digest(asdict(reference_receipt)) if reference_receipt else None,
                       "previous_receipt_sha256": digest(asdict(previous)) if previous else None,
                       "candidate_code_commit_declared": receipt.code_commit,
                       "oracle_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest()},
        "packet_parity": {"identity_basis": "ORDINAL_MAC_IPV4_PROTOCOL_FULL_FRAME_SHA256",
                          "reference_count": len(reference), "observed_count": len(frames),
                          "mismatches": dict(mismatch), "reference_directions": dict(reference_directions),
                          "observed_directions": dict(observed_directions)},
        "timestamp_parity": {"reference_resolution_ns": resolution,
                             "observed_resolution_ns": receipt.scope.resolution_ns,
                             "max_absolute_delta_ns": maximum_delta, "difference_bound_ns": timestamp_bound,
                             "same_window_required": True},
        "loss": loss,
        "reference_loss": reference_loss,
        "coverage": coverage,
        "reference_coverage": reference_coverage,
        "windows": windows,
    }


def qualify(
    pcap: bytes,
    frames: tuple[Frame, ...],
    receipt: Receipt,
    bindings: tuple[Binding, ...],
    *,
    reference_receipt: Receipt | None = None,
    previous: Receipt | None = None,
) -> dict:
    """Run the existing test-only fixture qualification."""
    return _compare(pcap, frames, receipt, bindings, reference_receipt=reference_receipt,
                    previous=previous, expected_purpose="TEST_ONLY")
