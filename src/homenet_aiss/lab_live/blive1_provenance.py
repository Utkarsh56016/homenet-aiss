"""Independently sealed candidate events and reference PCAP for offline comparison."""

from hashlib import sha256

from .blive0_cli import MAX_PCAP_BYTES, _frames
from .blive0_contract import Receipt
from .blive0_oracle import qualify

CANDIDATE_SCHEMA = "BLIVE1_CANDIDATE_SEAL_V1"
REFERENCE_SCHEMA = "BLIVE1_REFERENCE_SEAL_V1"


def _sealed(record, schema, hash_name, data):
    if type(record) is not dict or set(record) != {"schema", hash_name, "receipt"}:
        raise ValueError("invalid independent seal")
    if record["schema"] != schema or type(data) is not bytes or len(data) > MAX_PCAP_BYTES:
        raise ValueError("invalid seal schema or evidence")
    actual = sha256(data).hexdigest()
    if record[hash_name] != actual:
        raise ValueError("sealed evidence digest mismatch")
    receipt = record["receipt"]
    if type(receipt) is not dict or "pcap_sha256" in receipt:
        raise ValueError("invalid independent receipt")
    return actual, receipt


def qualify_sealed(candidate_events, candidate_seal, reference_pcap, reference_seal, bindings):
    """Check separate source artifacts and run the existing fixture-only oracle.

    Legacy oracle receipts require the reference hash in both inputs. Temporary
    in-memory adapter objects supply it only after both independent seals pass.
    The supplied candidate receipt does not contain or learn the reference hash.
    """
    event_hash, candidate = _sealed(candidate_seal, CANDIDATE_SCHEMA, "candidate_event_sha256",
                                    candidate_events)
    pcap_hash, reference = _sealed(reference_seal, REFERENCE_SCHEMA, "reference_pcap_sha256",
                                    reference_pcap)
    candidate_receipt = Receipt.from_mapping({**candidate, "pcap_sha256": pcap_hash})
    reference_receipt = Receipt.from_mapping({**reference, "pcap_sha256": pcap_hash})
    result = qualify(reference_pcap, _frames(candidate_events), candidate_receipt, bindings,
                     reference_receipt=reference_receipt)
    result["provenance"]["candidate_event_sha256"] = event_hash
    result["provenance"]["reference_pcap_sha256"] = pcap_hash
    result["provenance"]["legacy_receipt_hashes_are_internal_adapters"] = True
    return result
