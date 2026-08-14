# Safety And Validity Contract

artifact_status: NON-FINAL
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

This Plan 00-05 Task 1 contract tracer defines one passive observation path, safe action semantics, terminology controls, and the RQ3 adaptation barrier. It does not execute network actions, configure network devices, run captures, launch attacks, start deception services, train detectors, update thresholds, update policies, or perform adaptation.

## Safety Tracer

Tracer ID: `SAFETY-TRACE-PASSIVE-BRIDGE-RQ3-001`

Path:

```text
isolated testbed
-> passive traffic observation
-> hypothetical policy action vocabulary
-> safety controls
-> confirmed-malicious evidence provenance
-> held-out/adaptation barrier
-> pending safety/RQ3 gate
```

The tracer proves only that the contract can describe the boundary. It does not create experiment evidence or approve later active response.

## Passive Capture Topology

Topology ID: `TOP-PASSIVE-BRIDGE-001`

Preferred scientific path: Linux gateway/bridge passive capture.

| Field | Tracer value |
|---|---|
| Observed network segment | Isolated home-IoT testbed segment behind an approved Linux gateway/bridge. |
| Trusted components | Experiment controller, evidence capture host, frozen configs, approved gateway/bridge, evidence store. |
| Untrusted/attack components | Controlled attacker node, replay source, intentionally malicious test traffic inside the isolated testbed. |
| Capture point | Passive observation on the gateway/bridge path, before any later enforcement mechanism. |
| Traffic direction | Bidirectional IoT-device-to-gateway and gateway-to-testbed service traffic where approved. |
| Data path | Test device traffic crosses the Linux bridge/gateway and is observed passively for later flow/session records. |
| Management path | Separate management host/controller path for setup, approval records, and evidence custody. |
| Isolation boundary | The isolated testbed boundary prevents uncontrolled propagation to public networks or third-party systems. |
| Evidence path | Passive observation -> raw capture/flow evidence reference -> evidence ledger -> derived protocol only after later approved experiments. |
| Safety authority | Human safety reviewer and Phase 0 gate authority recorded in `RQ3-SAFETY-GATE-00`. |

Managed-switch SPAN/mirror capture remains an allowed preferred passive alternative. ARP spoofing is not the default capture design; any ARP-spoofing exception requires separate rationale, validity-impact record, and approval before use.

## Threat Model

### Assets

- test IoT devices or replay-equivalent device roles;
- Linux gateway/bridge;
- analysis host or Jetson Nano target when approved later;
- management host;
- data/evidence store;
- deception endpoint as a hypothetical future component only.

### Attacker Capability

- controlled replay or controlled attack traffic within the isolated testbed;
- bounded traffic generation under experiment-controller authority;
- no uncontrolled external propagation.

### Trusted Components

- experiment controller;
- evidence capture process and evidence store;
- frozen configs and contracts;
- approved Linux gateway/bridge or approved passive SPAN/mirror equivalent.

### Untrusted Or Adversarial Components

- controlled attacker node;
- replay source;
- intentionally malicious test traffic inside the isolated testbed.

### Prohibited Testing

- uncontrolled public-Internet testing;
- self-spreading malware;
- attacks against third-party systems;
- bypass of isolation controls;
- autonomous propagation;
- uncontrolled credential harvesting;
- destructive actions beyond approved testbed scope;
- live network-control implementation before its later safety gate.

## Action Semantics

This contract defines policy-action vocabulary only. It does not implement enforcement.

| Action | Scientific meaning | Enforcement status |
|---|---|---|
| `MONITOR` | Observe, log, or flag evidence with no traffic enforcement. | Semantics only; no runtime action. |
| `RATE_LIMIT` | Reduce allowed traffic rate under a later approved enforcement mechanism. | Requires later ownership, TTL, verification, rollback, and audit trail. |
| `BLOCK_CONTAIN` | Deny or contain selected traffic under a later approved enforcement mechanism. | Requires later target validation, TTL where appropriate, verification, rollback, and audit trail. |
| `REDIRECT` | Route selected traffic toward an approved isolated destination or deception endpoint. | Requires later destination validation, isolation proof, verification, rollback, and audit trail. |

`BLOCK_CONTAIN` must not be called VLAN isolation or VLAN quarantine unless actual VLAN reassignment/quarantine is implemented and validated. A firewall deny or DROP rule is BLOCK/CONTAIN terminology, not VLAN isolation.

## Action And Enforcement Separation

Policy action and enforcement implementation are separate layers.

Task 1 defines action semantics only. It adds no `iptables`, `nftables`, `tc`, DNAT, bridge, VLAN, route, or capture commands.

Later enforcement implementation must define:

- ownership and target validation;
- TTL or expiry where appropriate;
- verification probe;
- rollback;
- audit trail;
- human approval boundary.

## Data Zones

| Zone ID | Meaning | Entry rule | Exit/use rule |
|---|---|---|---|
| `TRUSTED_BENIGN_NORMALITY` | Approved benign evidence for normality learning. | Only sources approved as trusted benign under the split/label contract. | May fit benign-normality components only within approved training scope. |
| `CONFIRMED_MALICIOUS_OR_ADVERSARIAL` | Controlled malicious or adversarial evidence with deterministic/auditable provenance. | Requires confirmation criteria, provenance record, isolated boundary, and no label conflict. | May reach candidate adaptation barrier only; it must not enter trusted-benign normality learning without a separate approved exception experiment. |
| `HELD_OUT_EVALUATION` | Held-out family, variant, final-test scenario, final-test device, or equivalent protected evaluation evidence. | Assigned through the split/leakage contract. | Evaluation only after freeze; must not influence selection or adaptation. |
| `UNKNOWN_OR_AMBIGUOUS` | Evidence whose label, source, or provenance is not sufficient. | Any unresolved, conflicting, or ambiguous item. | Must not be treated as trusted benign or confirmed malicious until adjudicated. |

## Confirmed-Malicious Provenance Tracer

Tracer evidence ID: `MAL-EVID-CTRL-REPLAY-001`

Source route: controlled attack replay inside the isolated testbed.

| Field | Tracer value |
|---|---|
| Source experiment/controller | Future publication-grade experiment controller ID; unresolved until evidence-ledger run exists. |
| Capture/session ID | Future `session_id`; not created by Task 1. |
| Source device | Controlled attacker/replay node inside isolated testbed. |
| Target device | Test device or test service role inside isolated testbed; exact target unresolved. |
| Attack family | Known only if the controller label and mapping contract provide it. |
| Attack variant | Known only if the controller label and held-out mapping provide it. |
| Timestamp window | Future start/end timestamp from evidence ledger. |
| Ground-truth authority | Controlled replay scenario label plus experiment-controller record. |
| Evidence hash/ref | Future raw evidence hash/ref; not created by Task 1. |
| Isolation boundary | `TOP-PASSIVE-BRIDGE-001`. |
| Confirmation method | Controlled attack/replay + known experiment label + provenance record + isolated testbed + no label conflict. |
| Reviewer/approval ref | `RQ3-SAFETY-GATE-00`; pending. |
| Ambiguity flag | `false` only when all fields above are verified; otherwise unresolved. |

Detector output alone is not sufficient confirmed-malicious evidence. A high anomaly score must not become confirmed malicious without the deterministic provenance route above or another approved confirmation rule.

## Held-Out And Adaptation Barrier

Barrier ID: `ADAPT-BARRIER-RQ3-001`

The tracer stops here:

```text
confirmed malicious evidence
-> provenance validated
-> eligible_for_candidate_adaptation = maybe/proposed
-> held-out leakage check
-> STOP
```

The candidate evidence item must not be admitted if it would contaminate:

- held-out attack family;
- held-out attack variant;
- final-test scenario;
- final-test device;
- validation-only selection boundary;
- comparison baseline.

Held-out reference: `UR-SPLIT-IOT23-RQ3-HOLDOUT-001` and `LEAK-IOT23-ADAPTATION` remain unresolved in `SPLIT-IOT23-V2-PROPOSED-001`.

Task 1 does not update Isolation Forest, Autoencoder, thresholds, policy parameters, attack memory, supervised classifiers, production state, or any adaptation component.

## RQ3 Scientific Boundary

RQ3 status: provisional.

Adaptation contract status: inactive_or_pending.

Proposed disposition: unresolved.

Broad novelty is not claimed for IoT honeypots, adaptive honeypots, deception orchestration, continual IDS, honeypot data used for ML, or deception plus containment. The only remaining possible RQ3 residue is a bounded safety/evaluation question around confirmed malicious or deception-derived evidence, a separate adaptation component, leakage-safe held-out evaluation, and benign-safety checks. Task 1 does not decide whether RQ3 survives or is deferred.

## Deception Evidence Interface

Interface ID: `DECEPTION_EVIDENCE_PROVIDER_INTERFACE`

Deception is a replaceable evidence-producing interface. Cowrie may later be one implementation, but Cowrie is not locked as the scientific mechanism.

Minimum future interface fields:

- session ID;
- source identity;
- observed commands/events;
- ground-truth authority;
- timestamps;
- evidence hash;
- provenance;
- isolation boundary;
- feature-extraction version where evidence becomes features.

## Terminology Boundaries

Detector agreement must be described as detector consensus, model agreement, or reliability proxy. It must not be called calibrated confidence, probability of correctness, or calibrated certainty without experimental calibration evidence.

Network actions may use MONITOR, RATE_LIMIT, BLOCK, CONTAIN, BLOCK_CONTAIN, and REDIRECT. BLOCK_CONTAIN must not be called VLAN isolation or VLAN quarantine unless VLAN reassignment/quarantine is implemented and validated.

Vendor/manufacturer/OUI context may be described as a vendor prior, OUI-derived vendor context, or heuristic manufacturer-risk context. It is not exact device-specific CVE/CVSS attribution unless exact device/software identity and authoritative vulnerability mapping are known.

## Evidence Links

- `research/safety/terminology-glossary.json`
- `research/adaptation/adaptation-contract.json`
- `research/adaptation/rq3-disposition.json`
- `research/gates/safety-rq3-readiness.json`
- `research/contracts/split-leakage-contract.json`
- `research/contracts/model-threshold-policy-contract.json`
- `research/evaluation/ablation-matrix.json`

## Gate References

- `RQ3-SAFETY-GATE-00`
- `SAFETY-GATE-00`
- `RQ3-GATE-00`
- `EXP-GATE-00`
- `EVAL-GATE-00`
