# HomeNet-AiSS Research Position

artifact_status: NON-FINAL
claim_status: provisional
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

## Responsibility Boundary

This file records provisional research-position structure only. Codex may maintain IDs, cross-references, and validation structure, but may not approve novelty, final research gaps, final RQs, final hypotheses, contribution claims, RQ3 survival, or literature-lock status.

## Status Separation

| Status field | Current allowed use in Plan 00-02 checkpoint |
|--------------|----------------------------------------------|
| claim_status | `provisional` for all candidate claims. |
| contract_status | `proposed` or `unresolved`; no frozen methodology. |
| engineering_acceptance_status | May indicate artifact validation only; cannot imply research approval. |
| research_gate_status | `pending` until human scientific review in Plan 00-06. |
| hypothesis_outcome | `not_evaluated`; no experiment has been run. |

## Candidate Research Questions

| RQ ID | Candidate question | Status | Literature refs | Comparator refs | Gap-chain refs | Notes |
|-------|--------------------|--------|-----------------|-----------------|----------------|-------|
| RQ1 | Does the retained anomaly-detection design, including the candidate IF vs AE vs IF+AE comparison if still supported after literature review, improve IoT anomaly evidence under the locked dataset/feature/evaluation contract? | provisional | [] | [] | [] | Must be motivated by completed literature review before freeze. |
| RQ2 | Does a contextual detector-consensus-aware response policy reduce unnecessary containment while preserving attack-containment effectiveness compared with simpler detector-threshold and contextual-risk baselines? | provisional | [P-0001] | [COMP-0001] | [GAP-0001] | Primary candidate direction, not established novelty. |
| RQ3 | Can confirmed adversarial/deception evidence improve detection or response on unseen held-out attack variants without materially increasing benign false-positive or false-containment rates? | provisional | [] | [] | [] | Survival depends on D-27 and Plan 00-05/00-06 gates. |

## Candidate Hypotheses

| Hypothesis ID | Candidate hypothesis | Status | RQ refs | Evidence refs | Outcome |
|---------------|----------------------|--------|---------|---------------|---------|
| H1 | IF, AE, or IF+AE may differ in detection behavior under the locked IoT feature/schema contract. | provisional | RQ1 | [] | not_evaluated |
| H2 | Contextual detector-consensus-aware policy may reduce unnecessary containment while preserving attack-containment effectiveness against retained baselines. | provisional | RQ2 | [EVID-0001] | not_evaluated |
| H3 | Confirmed adversarial observations may improve held-out variant performance without unacceptable benign degradation. | provisional | RQ3 | [] | not_evaluated |

## Candidate Contributions

| Contribution ID | Candidate contribution | Boundary | Status | Evidence refs | Novelty-threat refs | Comparator refs |
|-----------------|------------------------|----------|--------|---------------|---------------------|-----------------|
| C-PRIMARY | Contextual detector-consensus-aware response policy for home IoT defence. | Primary candidate; not an established contribution. | provisional | [EVID-0001] | [NT-0001] | [COMP-0001] |
| C-SECONDARY-1 | Lightweight per-device or per-device-class anomaly detection on resource-constrained edge hardware. | Secondary direction. | provisional | [] | [] | [] |
| C-SECONDARY-2 | Deception-assisted/adversarial-feedback adaptation using confirmed malicious evidence. | Secondary/gated direction; RQ3 survival pending. | provisional | [] | [] | [] |
| C-SECONDARY-3 | End-to-end edge systems/resource evaluation. | Supporting evaluation direction. | provisional | [] | [] | [] |

## Gap Chains

| Gap-chain ID | Claimed gap | Supporting papers | What prior work already does | Unresolved issue | Proposed HomeNet-AiSS response | Experiment that would test it | Status |
|--------------|-------------|-------------------|------------------------------|------------------|-------------------------------|-------------------------------|--------|
| GAP-0001 | Provisional response-policy gap candidate. | P-0001 | See literature matrix and nearest-work dossier. | Unknown until full paper review and bounded corpus review. | Proposed contextual detector-consensus-aware response-policy comparison. | Proposed response-policy evaluation under later locked experiment/evaluation contracts. | provisional |

## Freeze-Readiness Register

| Record ID | Freeze-ready | Reason |
|-----------|--------------|--------|
| RQ1 | false | D-01 matrix incomplete; comparators not selected. |
| RQ2 | false | Only one tracer evidence chain exists; novelty threats unresolved. |
| RQ3 | false | D-27 survival predicate not reviewed; Plan 00-05 owns full disposition proposal. |
| C-PRIMARY | false | Nearest-work and contradiction review incomplete. |
| C-SECONDARY-1 | false | Edge anomaly-detection corpus incomplete. |
| C-SECONDARY-2 | false | Deception/adaptation literature and leakage-safe experiment feasibility incomplete. |
| C-SECONDARY-3 | false | Edge/system evaluation comparators incomplete. |

## Evidence Links

| Evidence ref | Linked IDs | Source | Status |
|--------------|------------|--------|--------|
| EVID-0001 | P-0001, RQ2, H2, C-PRIMARY, GAP-0001 | https://doi.org/10.1016/j.adhoc.2013.04.014 | provisional tracer only |

## Gate References

| Gate ref | Status | Notes |
|----------|--------|-------|
| LIT-GATE-00 | pending | Final literature lock requires human scientific approval after bounded review. |
