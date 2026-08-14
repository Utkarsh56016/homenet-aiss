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

## Inclusion / Exclusion Rationale Register

| Rationale ID | Applies to | Decision | Rationale | Reviewer action needed |
|--------------|------------|----------|-----------|------------------------|
| INR-0001 | P-0001 | include-as-tracer | Real DOI-linked IoT IDS paper useful to test evidence-chain structure. | Review full primary paper before using as substantive evidence. |

## Snowball Register

| Snowball ID | Direction | Seed paper | Candidate paper | Link basis | Status |
|-------------|-----------|------------|-----------------|------------|--------|
| SNOW-0001 | backward | P-0001 | pending | References section not reviewed in skeleton stage. | pending |
| SNOW-0002 | forward | P-0001 | pending | Citation graph not reviewed in skeleton stage. | pending |

## Bounded-Stopping Checklist

| Predicate ID | D-02 / D-03 predicate | Current state | Evidence refs | Blocking reason |
|--------------|------------------------|---------------|---------------|-----------------|
| STOP-01 | Nearest directly comparable systems identifiable | pending | [P-0001] | One tracer is insufficient. |
| STOP-02 | Strongest competing methods/baselines identified | pending | [] | Broad review not approved yet. |
| STOP-03 | Important recent work covered | pending | [] | Broad review not approved yet. |
| STOP-04 | Foundational older work covered where necessary | pending | [P-0001] | Only one foundational-style tracer recorded. |
| STOP-05 | Papers that could invalidate/narrow novelty documented | pending | [NT-0001] | Novelty-threat register initialized only. |
| STOP-06 | Contradictions/overlap reconciled | pending | [] | Not reviewed yet. |
| STOP-07 | Remaining uncertainty unlikely to change RQs/design | pending | [RU-0001] | Cannot be assessed before bounded review. |
