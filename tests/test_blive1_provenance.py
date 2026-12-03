from dataclasses import asdict, replace
from hashlib import sha256
import json
import struct

import pytest

from homenet_aiss.lab_live.b1_contract import Binding, digest
from homenet_aiss.lab_live.blive0_contract import ClockSample, Frame, Receipt, Scope
from homenet_aiss.lab_live.blive1_provenance import CANDIDATE_SCHEMA, REFERENCE_SCHEMA, qualify_sealed


def evidence():
    bindings = (
        Binding("a", "test-topology", "02:00:00:00:00:01", "192.0.2.1", 0, 10_000_000_000),
        Binding("b", "test-topology", "02:00:00:00:00:02", "192.0.2.2", 0, 10_000_000_000),
    )
    wire = bytes.fromhex("020000000002 020000000001 0800 4500 001c 0000 4000 4001 0000 c0000201 c0000202 0800 0000 0000 0000")
    pcap = struct.pack("<IHHIIII", 0xA1B23C4D, 2, 4, 0, 0, 65535, 1)
    pcap += struct.pack("<IIII", 6, 0, len(wire), len(wire)) + wire
    scope = Scope("test-boot", 1234, 17, "ha-o0", "candidate", "KERNEL_HOST_UTC", 1, 65535,
                  "a" * 64, digest([asdict(binding) for binding in bindings]))
    receipt = Receipt("candidate", scope, "0" * 64, "a" * 40,
                      ClockSample(5_000_000_000, 1_000_000_000, 1_000_000_000),
                      ClockSample(10_000_000_000, 6_000_000_000, 6_000_000_000), 0, 0, 0, 1)
    frame = Frame(0, 6_000_000_000, 2_000_000_100, len(wire), len(wire),
                  bindings[0].mac, bindings[1].mac, bindings[0].ip, bindings[1].ip,
                  frame_sha256=sha256(wire).hexdigest())
    events = (json.dumps(asdict(frame)) + "\n").encode()
    candidate = asdict(receipt)
    candidate.pop("pcap_sha256")
    reference = asdict(replace(receipt, segment_id="reference", scope=replace(scope, backend="reference")))
    reference.pop("pcap_sha256")
    return events, {"schema": CANDIDATE_SCHEMA, "candidate_event_sha256": sha256(events).hexdigest(),
                    "receipt": candidate}, pcap, {"schema": REFERENCE_SCHEMA,
                    "reference_pcap_sha256": sha256(pcap).hexdigest(), "receipt": reference}, bindings


def test_independent_seals_and_fixture_gate():
    events, candidate, pcap, reference, bindings = evidence()
    result = qualify_sealed(events, candidate, pcap, reference, bindings)
    assert result["status"] == "FIXTURE_PASS"
    assert result["live_source_qualification"] == "NOT_ESTABLISHED"
    assert result["provenance"]["candidate_event_sha256"] == sha256(events).hexdigest()
    assert result["provenance"]["reference_pcap_sha256"] == sha256(pcap).hexdigest()
    assert "pcap_sha256" not in candidate["receipt"]


@pytest.mark.parametrize("which", ["events", "pcap", "candidate_receipt", "schema"])
def test_tamper_is_rejected(which):
    events, candidate, pcap, reference, bindings = evidence()
    if which == "events":
        events += b" "
    elif which == "pcap":
        pcap += b" "
    elif which == "candidate_receipt":
        candidate["receipt"]["pcap_sha256"] = sha256(pcap).hexdigest()
    else:
        candidate["schema"] = REFERENCE_SCHEMA
    with pytest.raises(ValueError):
        qualify_sealed(events, candidate, pcap, reference, bindings)
