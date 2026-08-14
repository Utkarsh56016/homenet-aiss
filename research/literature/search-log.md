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

## Snowball Register

| Snowball ID | Direction | Seed paper | Candidate paper | Link basis | Status |
|-------------|-----------|------------|-----------------|------------|--------|
| SNOW-0001 | backward | P-0001 | pending | References section not reviewed in skeleton stage. | pending |
| SNOW-0002 | forward | P-0001 | pending | Citation graph not reviewed in skeleton stage. | pending |
| SNOW-0003 | backward | P-0011 | P-0002, P-0007, P-0008 | ETASR references include N-BaIoT, Edge-IIoTset, TON_IoT. | candidate |
| SNOW-0004 | backward | P-0010 | pending | MDPI references not yet mined beyond publisher verification. | pending |

## Bounded-Stopping Checklist

| Predicate ID | D-02 / D-03 predicate | Current state | Evidence refs | Blocking reason |
|--------------|------------------------|---------------|---------------|-----------------|
| STOP-01 | Nearest directly comparable systems identifiable | pending | [P-0001] | One tracer is insufficient. |
| STOP-02 | Strongest competing methods/baselines identified | partial-pass-a | [COMP-0002, COMP-0003, COMP-0004, COMP-0005, COMP-0009, COMP-0010] | PASS A only; PASS B/C not reviewed. |
| STOP-03 | Important recent work covered | partial-pass-a | [P-0004, P-0005, P-0010, P-0011] | PASS A only; not exhaustive. |
| STOP-04 | Foundational older work covered where necessary | partial-pass-a | [P-0001, P-0002, P-0003] | PASS A only; snowballing incomplete. |
| STOP-05 | Papers that could invalidate/narrow novelty documented | partial-pass-a | [NT-0001, NT-0002, NT-0003, NT-0004, NT-0005, NT-0009, NT-0010] | PASS A novelty threats recorded; PASS B/C pending. |
| STOP-06 | Contradictions/overlap reconciled | pending | [] | Not reviewed yet. |
| STOP-07 | Remaining uncertainty unlikely to change RQs/design | pending | [RU-0001] | Cannot be assessed before bounded review. |
