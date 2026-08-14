# HomeNet-AiSS Literature Search Log

artifact_status: NON-FINAL
claim_status: provisional
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

## Search Workflow Boundary

Plugin/search summaries are discovery aids only. Important scientific claims must be checked against primary paper, publisher, DOI, or official repository evidence before they can support a gap, RQ, hypothesis, comparator, or contribution.

## Search-Run ID Convention

Search runs use `SR-YYYYMMDD-NNN`, where the date is the UTC/local execution date recorded by the reviewer and `NNN` is a zero-padded run number for that date.

## Search Log

| Search-run ID | Source / index | Query | Date | Result count | Screening decision | Included IDs | Excluded / deferred IDs | Backward snowball links | Forward snowball links | Bounded stopping contribution | Notes |
|---------------|----------------|-------|------|--------------|--------------------|--------------|-------------------------|-------------------------|------------------------|-------------------------------|-------|
| SR-20260814-001 | Web scholarly/publisher discovery leading to DOI record | `SVELTE Real-time intrusion detection in the Internet of Things DOI` | 2026-08-14 | Not used as corpus count | Include one tracer only | P-0001 | [] | pending-primary-review | pending-primary-review | Establishes skeleton path for nearest-work evidence; does not satisfy bounded stopping. | DOI verified at https://doi.org/10.1016/j.adhoc.2013.04.014. |
| SR-20260814-002 | Consensus scholarly discovery | `IoT anomaly detection per-device autoencoder Isolation Forest edge IDS benchmark dataset limitations` | 2026-08-14 | 10 returned | Candidate discovery for PASS A | P-0004, P-0005 | Bachar 2026 deferred until publisher verification in SR-20260814-005; other results held for later review | pending | pending | Identified IF/AE/edge-resource candidates; not exhaustive. | Discovery summaries treated as candidate evidence only. |
| SR-20260814-003 | Web scholarly/primary discovery | `N-BaIoT`, `Kitsune`, `IoT-23`, `Edge-IIoTset` primary/official sources | 2026-08-14 | Not used as corpus count | Include verified PASS A sources | P-0002, P-0003, P-0006, P-0007 | Kaggle/rehosted copies excluded where official sources exist | pending | pending | Verifies per-device AE, ensemble AE, and dataset records. | arXiv/UCI/GitHub/Zenodo/IEEE-style records used. |
| SR-20260814-004 | Web scholarly/primary discovery | `IoT IDS dataset benchmark limitations`, `TON_IoT`, `Arnaboldi Morisset IoT IDS evaluation` | 2026-08-14 | Not used as corpus count | Include dataset/design and review-background evidence | P-0008, P-0009 | Generic survey/product pages excluded | pending | pending | Adds dataset/testbed and evaluation-limitation evidence. | Arnaboldi & Morisset recorded as arXiv preprint/review background, not comparator. |
| SR-20260814-005 | Web/publisher verification | `Discretized-Isolation Forest`, `Quantized autoencoder RT-IoT2022`, `Edge AI smart homes DOI`, `Hybrid Autoencoder Isolation Forest DOI` | 2026-08-14 | Not used as corpus count | Include high-priority PASS A novelty threats and resource comparators | P-0004, P-0005, P-0010, P-0011 | Non-primary summaries excluded when publisher/DOI pages available | pending | pending | Verifies high-priority IF/AE edge and IF+AE novelty threats. | PASS A only; no response-policy claims inferred. |
| SR-20260814-006 | Consensus/web scholarly discovery | `risk-aware automated intrusion response asset value response cost intrusion response selection`; `IoT IIoT CVSS vulnerability asset criticality risk assessment intrusion response mitigation`; `uncertainty confidence detector disagreement consensus intrusion response automated mitigation`; exact-title PASS B searches | 2026-08-14 | Bounded PASS B checkpoint, not exhaustive | Candidate discovery for PASS B | P-0012, P-0013, P-0014, P-0015, P-0016, P-0017, P-0018, P-0019, P-0020, P-0021, P-0022 | Generic SOC surveys and detector-only ensemble papers deferred unless they materially constrain RQ2 | pending | pending | Identified decisive risk/cost/response-policy novelty threats and context/reliability comparators. | Discovery summaries treated as candidate evidence only. |
| SR-20260814-007 | Primary/publisher/official verification mini-pass | DOI/publisher/official repository checks for PASS B priority set and optional Hughes model-free IRS | 2026-08-14 | 11 retained records | Persist reviewed PASS B evidence with PARTIAL/UNVERIFIED fields where primary-method access was incomplete | P-0012, P-0013, P-0014, P-0015, P-0016, P-0017, P-0018, P-0019, P-0020, P-0021, P-0022 | Full RL/CMDP baselines deferred unless final RQ2 requires them; broad claim freeze deferred | pending | pending | Narrows RQ2 away from broad risk-aware automated-response novelty. | No PASS C evidence collected; no literature lock approval. |

## Inclusion / Exclusion Rationale Register

| Rationale ID | Applies to | Decision | Rationale | Reviewer action needed |
|--------------|------------|----------|-----------|------------------------|
| INR-0001 | P-0001 | include-as-tracer | Real DOI-linked IoT IDS paper useful to test evidence-chain structure. | Review full primary paper before using as substantive evidence. |
| INR-0002 | P-0002 | include-pass-a | Strong per-device deep-autoencoder IoT anomaly baseline and novelty threat to per-device benign-normality AE claims. | Do not claim exact train/split methodology beyond verified evidence. |
| INR-0003 | P-0003 | include-pass-a | Online unsupervised NIDS, ensemble-autoencoder comparator, and edge/resource-feasibility comparator. | Do not call smart-home or device-specific without primary-paper evidence. |
| INR-0004 | P-0004 | include-pass-a | Strong IF algorithm/resource-efficiency comparator. | Record iPhone edge-sensor benchmark limitation; not direct IoT network-intrusion comparator. |
| INR-0005 | P-0005 | include-pass-a | Strong lightweight AE/resource comparator, benign-normality-learning precedent, Raspberry-Pi deployment evidence. | Resolve preprocessing/split standardization question before borrowing methodology. |
| INR-0006 | P-0006, P-0007, P-0008 | include-pass-a | Dataset/benchmark/experimental-design evidence. | Do not treat as detector-model comparators. |
| INR-0007 | P-0009 | include-background | Review/background evidence for IoT IDS evaluation limitations. | Preserve preprint/review status; not a primary experimental comparator. |
| INR-0008 | P-0010 | include-high-priority-threat | Smart-home IF/LSTM-AE edge anomaly detection is a high-priority novelty threat. | Do not infer response-policy capability from anomaly detection alone. |
| INR-0009 | P-0011 | include-high-priority-threat | AE feature extraction plus IF anomaly identification is a high-priority novelty threat to generic AE+IF-combination claims. | Do not infer contextual risk or autonomous response capability. |
| INR-0010 | P-0012 | include-pass-b-high-priority-threat | Dynamic countermeasure selection establishes response-cost and operational-disruption-aware countermeasure selection as prior art. | Mark implementation/evaluation fields PARTIAL where full primary details were unavailable. |
| INR-0011 | P-0013 | include-pass-b-high-priority-threat | ARITO establishes risk-impact/response-impact-aware automated response with feedback. | Do not generalize to home-IoT gateway settings without a comparator contract. |
| INR-0012 | P-0014 | include-pass-b-high-priority-threat | Kholidy ARC establishes asset-criticality-aware autonomous CPS mitigation using abstract-level verified evidence. | Keep full method/testbed details PARTIAL until full paper review. |
| INR-0013 | P-0015 | include-pass-b-high-priority-threat | SH-IDS provides direct/adjacent 5G-IoT uncertainty/safety-aware automated response evidence. | Do not require a full RL/CMDP baseline unless final RQ2 makes it necessary. |
| INR-0014 | P-0016 | include-pass-b-direct-comparator | Gelenbe et al. verifies IoT closed-loop detection plus RL/SDN mitigation with QoS-aware rerouting. | Treat evaluation as preliminary and platform comparability as unresolved. |
| INR-0015 | P-0017 | include-pass-b-baseline | Cost-sensitive IRS provides a feasible interpretable baseline family for response-cost-aware policy comparison. | Do not freeze exact formulas, weights, thresholds, or action costs. |
| INR-0016 | P-0018 | include-pass-b-high-priority-threat | ACBIRS establishes adaptive cost-based response with target service/data value and feedback. | Keep method/evaluation details PARTIAL without full primary access. |
| INR-0017 | P-0019 | include-pass-b-domain-adjacent | REACT provides embedded dynamic response-selection evidence with cost/benefit and resource measurements in vehicles. | Treat as domain-adjacent, not direct home-IoT proof. |
| INR-0018 | P-0020 | include-pass-b-supporting-risk | ICASS establishes context-aware CVSS-style IoT/IIoT risk scoring. | Not a response-policy comparator by itself and not exact HomeNet-AiSS device CVE attribution. |
| INR-0019 | P-0021 | include-pass-b-reliability | ICDF is the strongest reviewed detector-reliability/disagreement record, but reviewed evidence does not verify response-severity gating. | Do not call agreement validated probabilistic confidence. |
| INR-0020 | P-0022 | include-pass-b-optional | Hughes et al. materially constrains response-utility and operational-disruption framing through model-free RL on a virtualized testbed. | Treat as conceptual prior art unless final RQ2 requires RL comparison. |

## Snowball Register

| Snowball ID | Direction | Seed paper | Candidate paper | Link basis | Status |
|-------------|-----------|------------|-----------------|------------|--------|
| SNOW-0001 | backward | P-0001 | pending | References section not reviewed in skeleton stage. | pending |
| SNOW-0002 | forward | P-0001 | pending | Citation graph not reviewed in skeleton stage. | pending |
| SNOW-0003 | backward | P-0011 | P-0002, P-0007, P-0008 | ETASR references include N-BaIoT, Edge-IIoTset, TON_IoT. | candidate |
| SNOW-0004 | backward | P-0010 | pending | MDPI references not yet mined beyond publisher verification. | pending |
| SNOW-0005 | backward | P-0013 | P-0017 | ARITO references Stakhanova/Strasburg cost-sensitive intrusion response work. | candidate |
| SNOW-0006 | backward | P-0019 | P-0012, P-0017, P-0018 | REACT references established IRS response-selection families. | candidate |
| SNOW-0007 | forward | P-0017 | P-0012, P-0013, P-0018, P-0022 | Cost-sensitive IRS appears as foundational response-selection prior art in later papers. | candidate |

## Bounded-Stopping Checklist

| Predicate ID | D-02 / D-03 predicate | Current state | Evidence refs | Blocking reason |
|--------------|------------------------|---------------|---------------|-----------------|
| STOP-01 | Nearest directly comparable systems identifiable | pending | [P-0001] | One tracer is insufficient. |
| STOP-02 | Strongest competing methods/baselines identified | partial-pass-a-pass-b | [COMP-0002, COMP-0003, COMP-0004, COMP-0005, COMP-0009, COMP-0010, COMP-0011, COMP-0012, COMP-0014, COMP-0015, COMP-0016, COMP-0020, COMP-0022, COMP-0023, COMP-0024, COMP-0025] | PASS C pending; final comparators not frozen. |
| STOP-03 | Important recent work covered | partial-pass-a-pass-b | [P-0004, P-0005, P-0010, P-0011, P-0015, P-0019, P-0022] | PASS C pending; coverage is bounded, not exhaustive. |
| STOP-04 | Foundational older work covered where necessary | partial-pass-a-pass-b | [P-0001, P-0002, P-0003, P-0013, P-0017, P-0018] | PASS C pending; snowballing remains incomplete. |
| STOP-05 | Papers that could invalidate/narrow novelty documented | partial-pass-a-pass-b | [NT-0001, NT-0002, NT-0003, NT-0004, NT-0005, NT-0009, NT-0010, NT-0011, NT-0012, NT-0013, NT-0014, NT-0015, NT-0016, NT-0017] | PASS B narrows RQ2; PASS C still pending. |
| STOP-06 | Contradictions/overlap reconciled | partial-pass-a-pass-b | [CONTRA-0002, CONTRA-0003, OVERLAP-0007, OVERLAP-0008, OVERLAP-0009, OVERLAP-0010, OVERLAP-0011] | PASS C and final synthesis still pending. |
| STOP-07 | Remaining uncertainty unlikely to change RQs/design | pending | [RU-0001, RU-0005, RU-0006, RU-0007, RU-0008, RU-0009, RU-0010] | PASS B leaves RQ2 provisional and PASS C pending. |
