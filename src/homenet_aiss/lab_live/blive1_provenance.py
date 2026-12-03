"""Independently sealed candidate events and reference PCAP for offline comparison."""

from hashlib import sha256

from .b1_contract import canonical_bytes
from .blive0_cli import MAX_PCAP_BYTES, MAX_RECEIPT_BYTES, _frames
from .blive0_contract import Receipt
from .blive0_oracle import qualify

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


def qualify_sealed(candidate_events, candidate_seal, reference_pcap, reference_seal, bindings):
    """Check separate source artifacts and run the existing fixture-only oracle.

    Legacy oracle receipts require the reference hash in both inputs. Temporary
    in-memory adapter objects supply it only after both independent seals pass.
    The supplied candidate receipt does not contain or learn the reference hash.
    V1 envelopes leave receipt metadata unbound and are labelled accordingly.
    V2 envelopes bind their own canonical receipts and artifact bytes. V3
    candidate envelopes additionally bind the instrumentation. Hashes
    check consistency only and do not authenticate the sources or observations.
    """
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
    result = qualify(reference_pcap, _frames(candidate_events), candidate_receipt, bindings,
                     reference_receipt=reference_receipt)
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
