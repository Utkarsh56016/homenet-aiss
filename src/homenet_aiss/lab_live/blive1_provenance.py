"""Independently sealed candidate events and reference PCAP for offline comparison."""

from hashlib import sha256
import json

from homenet_aiss.ingestion.monitor import FILTER

from .b1_contract import canonical_bytes
from .blive0_cli import MAX_PCAP_BYTES, MAX_RECEIPT_BYTES, _frames
from .blive0_contract import Receipt
from .blive0_oracle import _compare, qualify

CANDIDATE_SCHEMA = "BLIVE1_CANDIDATE_SEAL_V1"
REFERENCE_SCHEMA = "BLIVE1_REFERENCE_SEAL_V1"
CANDIDATE_SCHEMA_V2 = "BLIVE1_CANDIDATE_SEAL_V2"
REFERENCE_SCHEMA_V2 = "BLIVE1_REFERENCE_SEAL_V2"
INSTRUMENTED_CANDIDATE_SCHEMA = "BLIVE1_CANDIDATE_SEAL_V3"
MAX_INSTRUMENTATION_BYTES = 512 * 1024


def _sealed(record, schema, hash_name, data):
    if type(record) is not dict:
        raise ValueError("invalid independent seal")
    legacy = record.get("schema") == schema.replace("_V2", "_V1")
    expected = {"schema", hash_name, "receipt"}
    if not legacy:
        expected.add("receipt_sha256")
    if set(record) != expected:
        raise ValueError("invalid independent seal")
    if record["schema"] not in (schema, schema.replace("_V2", "_V1")) or type(data) is not bytes or len(data) > MAX_PCAP_BYTES:
        raise ValueError("invalid seal schema or evidence")
    actual = sha256(data).hexdigest()
    if record[hash_name] != actual:
        raise ValueError("sealed evidence digest mismatch")
    receipt = record["receipt"]
    if type(receipt) is not dict or "pcap_sha256" in receipt:
        raise ValueError("invalid independent receipt")
    encoded = canonical_bytes(receipt)
    if len(encoded) > MAX_RECEIPT_BYTES:
        raise ValueError("receipt exceeds the evidence bound")
    receipt_hash = sha256(encoded).hexdigest()
    if not legacy and record["receipt_sha256"] != receipt_hash:
        raise ValueError("sealed receipt digest mismatch")
    return actual, None if legacy else receipt_hash, receipt


def _review_instrumentation(instrumentation, candidate):
    """Check recorded clock and counters; unresolved capture remains inconclusive."""
    reasons = {"SOURCE_AUTHENTICITY_NOT_ESTABLISHED"}
    samples = instrumentation.get("clock_samples")
    if type(samples) is not list or len(samples) < 2 or len(samples) > 8192:
        reasons.add("CLOCK_SAMPLES_MISSING_OR_INVALID")
    else:
        previous = None
        for sample in samples:
            fields = ("utc_ns", "monotonic_ns", "boottime_ns", "uncertainty_ns")
            if (type(sample) is not dict or set(sample) != set(fields)
                    or any(type(sample[name]) is not int or sample[name] < 0 for name in fields)
                    or sample["uncertainty_ns"] > 20_000_000):
                reasons.add("CLOCK_SAMPLES_MISSING_OR_INVALID")
                break
            if previous is not None:
                elapsed = sample["monotonic_ns"] - previous["monotonic_ns"]
                allowance = 20_000_000 + sample["uncertainty_ns"] + previous["uncertainty_ns"]
                if (elapsed <= 0 or elapsed > 1_000_000_000 or any(
                        abs(sample[field] - previous[field] - elapsed) > allowance
                        for field in ("utc_ns", "boottime_ns"))):
                    reasons.add("CLOCK_DISCONTINUITY_OR_SAMPLING_GAP")
            previous = sample
        for sample, boundary in ((samples[0], candidate.ready), (samples[-1], candidate.stopped)):
            if (type(sample) is not dict or boundary is None
                    or any(sample.get(name) != getattr(boundary, name)
                           for name in ("utc_ns", "monotonic_ns", "boottime_ns"))):
                reasons.add("CLOCK_BOUNDARY_MISMATCH")
    stats = instrumentation.get("socket_stats")
    if (type(stats) is not dict or stats.get("kernel_drops") != candidate.kernel_drops
            or stats.get("kernel_drops") is None):
        reasons.add("KERNEL_COUNTER_UNKNOWN_OR_INCONSISTENT")
    if instrumentation.get("capture_completeness") != "ESTABLISHED":
        reasons.add("CAPTURE_COMPLETENESS_UNKNOWN")
    return reasons


def _compare_sealed(candidate_events, candidate_seal, reference_pcap, reference_seal, bindings, *, purpose):
    """Check separate source artifacts and run the existing fixture-only oracle.

    Legacy oracle receipts require the reference hash in both inputs. Temporary
    in-memory adapter objects supply it only after both independent seals pass.
    The supplied candidate receipt does not contain or learn the reference hash.
    V1 envelopes leave receipt metadata unbound and are labelled accordingly.
    V2 envelopes bind their own canonical receipts and artifact bytes. V3
    candidate envelopes additionally bind the instrumentation. Hashes
    check consistency only and do not authenticate the sources or observations.
    """
    if purpose == "OFFLINE_REVIEW":
        if (type(candidate_seal) is not dict
                or candidate_seal.get("schema") != INSTRUMENTED_CANDIDATE_SCHEMA
                or type(reference_seal) is not dict
                or reference_seal.get("schema") != REFERENCE_SCHEMA_V2):
            raise ValueError("offline review requires independently sealed V3 candidate and V2 reference")
    instrumentation_hash = None
    if type(candidate_seal) is dict and candidate_seal.get("schema") == INSTRUMENTED_CANDIDATE_SCHEMA:
        if set(candidate_seal) != {"schema", "candidate_event_sha256", "receipt_sha256",
                                   "instrumentation_sha256", "receipt", "instrumentation"}:
            raise ValueError("invalid instrumented candidate seal")
        instrumentation = candidate_seal["instrumentation"]
        if type(instrumentation) is not dict or instrumentation.get("receipt") != candidate_seal["receipt"]:
            raise ValueError("candidate instrumentation receipt mismatch")
        encoded = canonical_bytes(instrumentation)
        if len(encoded) > MAX_INSTRUMENTATION_BYTES:
            raise ValueError("candidate instrumentation exceeds the evidence bound")
        instrumentation_hash = sha256(encoded).hexdigest()
        if candidate_seal["instrumentation_sha256"] != instrumentation_hash:
            raise ValueError("candidate instrumentation digest mismatch")
        candidate_for_check = {
            key: candidate_seal[key]
            for key in ("candidate_event_sha256", "receipt_sha256", "receipt")
        }
        candidate_for_check["schema"] = CANDIDATE_SCHEMA_V2
    else:
        candidate_for_check = candidate_seal
    event_hash, candidate_receipt_hash, candidate = _sealed(
        candidate_for_check, CANDIDATE_SCHEMA_V2, "candidate_event_sha256", candidate_events)
    pcap_hash, reference_receipt_hash, reference = _sealed(reference_seal, REFERENCE_SCHEMA_V2, "reference_pcap_sha256",
                                    reference_pcap)
    candidate_receipt = Receipt.from_mapping({**candidate, "pcap_sha256": pcap_hash})
    reference_receipt = Receipt.from_mapping({**reference, "pcap_sha256": pcap_hash})
    if purpose == "TEST_ONLY":
        result = qualify(reference_pcap, _frames(candidate_events), candidate_receipt, bindings,
                         reference_receipt=reference_receipt)
    else:
        if ({binding.ip for binding in bindings} != {"10.250.42.10", "10.250.42.20"}
                or candidate_receipt.scope.interface != "ha-o0"
                or reference_receipt.scope.interface != "ha-o0"
                or candidate_receipt.scope.filter_sha256 != sha256(FILTER.encode()).hexdigest()
                or reference_receipt.scope.filter_sha256 != sha256(FILTER.encode()).hexdigest()):
            raise ValueError("offline review requires the approved owned-lab tap and endpoints")
        frames = _frames(candidate_events)
        result = _compare(reference_pcap, frames, candidate_receipt, bindings,
                          reference_receipt=reference_receipt, expected_purpose="OFFLINE_REVIEW")
        result["schema"] = "B_LIVE1_OFFLINE_REVIEW_REPORT_V1"
        result["purpose"] = "OFFLINE_REVIEW"
        for loss in (result["loss"], result["reference_loss"]):
            if loss is not None:
                for counter in loss.values():
                    if counter["status"] == "FIXTURE_REPORTED":
                        counter["status"] = "SOURCE_REPORTED"
        review_reasons = _review_instrumentation(instrumentation, candidate_receipt)
        # V2 reference receipts include endpoint samples, not a periodic clock trace.
        review_reasons.add("REFERENCE_PERIODIC_CLOCK_SAMPLES_UNAVAILABLE")
        review_reasons.add("REFERENCE_INSTRUMENTATION_UNVERIFIED")
        if any(after.event_time_ns < before.event_time_ns for before, after in zip(frames, frames[1:])):
            review_reasons.add("EVENT_TIMESTAMP_REVERSED")
        result["reasons"] = sorted(set(result["reasons"]) | review_reasons)
        result["status"] = "INELIGIBLE"
        for window in result["windows"]:
            window["reasons"] = sorted(set(window["reasons"]) | review_reasons)
            window["status"] = "INELIGIBLE"
        result["limitations"] = ["ARTIFACT_HASHES_DO_NOT_AUTHENTICATE_CAPTURE",
                                 "LIVE_SOURCE_QUALIFICATION_REQUIRES_SEPARATE_REVIEW"]

    result["provenance"]["candidate_event_sha256"] = event_hash
    result["provenance"]["candidate_instrumentation_sha256"] = instrumentation_hash
    result["provenance"]["reference_pcap_sha256"] = pcap_hash
    result["provenance"]["candidate_receipt_sha256"] = candidate_receipt_hash
    result["provenance"]["reference_receipt_sha256"] = reference_receipt_hash
    result["provenance"]["candidate_receipt_binding"] = (
        "UNBOUND_LEGACY_V1" if candidate_receipt_hash is None else "CANONICAL_SHA256"
    )
    result["provenance"]["reference_receipt_binding"] = (
        "UNBOUND_LEGACY_V1" if reference_receipt_hash is None else "CANONICAL_SHA256"
    )
    result["provenance"]["legacy_receipt_hashes_are_internal_adapters"] = True
    return result



def qualify_sealed(candidate_events, candidate_seal, reference_pcap, reference_seal, bindings):
    """Compare independently sealed TEST_ONLY fixture evidence."""
    return _compare_sealed(candidate_events, candidate_seal, reference_pcap, reference_seal,
                           bindings, purpose="TEST_ONLY")


def review_sealed(candidate_events, candidate_seal, reference_pcap, reference_seal, bindings, *,
                  candidate_seal_bytes, finalized_bytes):
    """Compare finalized evidence for offline review without qualifying live capture."""
    if (type(candidate_seal_bytes) is not bytes or len(candidate_seal_bytes) > MAX_INSTRUMENTATION_BYTES
            or type(finalized_bytes) is not bytes or len(finalized_bytes) > 4096):
        raise ValueError("candidate finalization evidence missing or oversized")
    try:
        seal_on_disk = json.loads(candidate_seal_bytes)
        marker = json.loads(finalized_bytes)
    except (ValueError, UnicodeDecodeError) as error:
        raise ValueError("malformed candidate finalization evidence") from error
    if seal_on_disk != candidate_seal or type(marker) is not dict:
        raise ValueError("candidate finalized seal does not match supplied receipt")
    if (set(marker) != {"schema", "event_sha256", "candidate_seal_sha256"}
            or marker["schema"] != "BLIVE1_CANDIDATE_FINAL_V1"
            or marker["event_sha256"] != sha256(candidate_events).hexdigest()
            or marker["candidate_seal_sha256"] != sha256(candidate_seal_bytes).hexdigest()):
        raise ValueError("candidate finalization marker mismatch")
    return _compare_sealed(candidate_events, candidate_seal, reference_pcap, reference_seal,
                           bindings, purpose="OFFLINE_REVIEW")
