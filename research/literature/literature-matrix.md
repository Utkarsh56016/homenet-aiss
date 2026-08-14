# HomeNet-AiSS Literature Matrix

artifact_status: NON-FINAL
claim_status: provisional
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

## ID Conventions

| ID kind | Pattern | Purpose |
|---------|---------|---------|
| Paper | `P-0001` | Stable bibliographic evidence record. |
| Search run | `SR-YYYYMMDD-NNN` | Reproducible discovery/search execution record. |
| Gap chain | `GAP-0001` | D-05 gap chain from evidence to proposed experiment. |
| Nearest work | `NW-0001` | Directly comparable system or family. |
| Comparator | `COMP-0001` | Meaningful experimental baseline/comparator candidate. |
| Research question | `RQ1` | Candidate research question record. |
| Hypothesis | `H1` | Candidate hypothesis record. |
| Contribution | `C-PRIMARY`, `C-SECONDARY-N` | Candidate contribution boundary record. |
| Contradiction | `CONTRA-0001` | Evidence that conflicts with or narrows a candidate claim. |
| Overlap | `OVERLAP-0001` | Prior-work overlap with HomeNet-AiSS scope. |
| Novelty threat | `NT-0001` | Paper or result that may invalidate/narrow novelty. |
| Residual uncertainty | `RU-0001` | Literature uncertainty that may affect RQs or design. |

## D-01 Coverage Categories

| Category ID | Required dimension | Coverage status | Evidence IDs | Notes |
|-------------|--------------------|-----------------|--------------|-------|
| D01-CAT-01 | IoT anomaly detection / per-device / per-class approaches | pending-review | [] | Skeleton only; broad corpus not populated yet. |
| D01-CAT-02 | Isolation Forest | pending-review | [] | Skeleton only. |
| D01-CAT-03 | Autoencoder | pending-review | [] | Skeleton only. |
| D01-CAT-04 | IF + AE / ensemble-style anomaly detection | pending-review | [] | Skeleton only. |
| D01-CAT-05 | Contextual risk fusion | pending-review | [] | Skeleton only. |
| D01-CAT-06 | Vulnerability context | pending-review | [] | Skeleton only. |
| D01-CAT-07 | Device criticality / importance context | pending-review | [] | Skeleton only. |
| D01-CAT-08 | Uncertainty / calibration | pending-review | [] | Skeleton only. |
| D01-CAT-09 | Detector disagreement / consensus / model agreement | pending-review | [] | Skeleton only. |
| D01-CAT-10 | Confidence-aware or uncertainty-aware response | pending-review | [] | Skeleton only. |
| D01-CAT-11 | Autonomous/adaptive intrusion response and containment | pending-review | ["P-0001"] | Tracer only; not a bounded-review conclusion. |
| D01-CAT-12 | IoT honeypots / cyber deception | pending-review | [] | Skeleton only. |
| D01-CAT-13 | Deception-assisted / adversarial-feedback adaptation | pending-review | [] | Skeleton only. |
| D01-CAT-14 | Resource-constrained / edge IDS | pending-review | ["P-0001"] | Tracer only; not sufficient for lock. |
| D01-CAT-15 | IoT benchmark and dataset limitations | pending-review | [] | Skeleton only. |

## Literature Matrix

| Paper ID | Bibliographic identity | Year | Venue | DOI / durable source | Source verification | Study scope | Data / testbed | Detector / method | Context signals | Response / action | Uncertainty / consensus | Deception / adaptation | Edge / resource evidence | Benchmark limitations | Reported findings | Inclusion rationale | Exclusion / caution rationale | Gap-chain refs | Status |
|----------|------------------------|------|-------|----------------------|---------------------|-------------|----------------|-------------------|-----------------|-------------------|-------------------------|------------------------|--------------------------|----------------------|-------------------|--------------------|-------------------------------|----------------|--------|
| P-0001 | Shahid Raza, Linus Wallgren, Thiemo Voigt. "SVELTE: Real-time intrusion detection in the Internet of Things." | 2013 | Ad Hoc Networks | DOI: https://doi.org/10.1016/j.adhoc.2013.04.014 | DOI/publisher page reached from search run SR-20260814-001 on 2026-08-14. | IDS for IoT/6LoWPAN routing attacks. | Contiki/6LoWPAN evaluation as described by the publisher record; full paper review pending. | Routing/topology inconsistency detection; not recorded here as anomaly ML evidence until primary-paper review is complete. | Border-router/topology context. | Includes intrusion-detection system behavior; exact response/containment semantics pending primary-paper review. | No calibrated-confidence claim recorded. | No HomeNet-AiSS deception/adaptation conclusion drawn. | Resource-constrained IoT setting; details pending primary-paper review. | Not a home IoT gateway dataset benchmark; implications pending review. | Publisher/DOI record identifies a real IoT IDS; detailed findings pending primary-paper review. | Minimal tracer for nearest-work/comparator/gap-chain structure. | Provisional only; cannot establish novelty, final gap, or RQ freeze. | GAP-0001 | provisional-evidence |

## Gap Chains

| Gap-chain ID | Claimed gap | Supporting papers | What prior work already does | Unresolved issue | Proposed HomeNet-AiSS response | Experiment that would test it | Comparator refs | Novelty-threat refs | Status |
|--------------|-------------|-------------------|------------------------------|------------------|-------------------------------|-------------------------------|-----------------|--------------------|--------|
| GAP-0001 | Provisional tracer: prior IoT IDS work demonstrates edge-constrained detection, but the HomeNet-AiSS candidate asks whether contextual detector-consensus-aware response policy can reduce unnecessary containment while preserving attack containment. | P-0001 | SVELTE is recorded as a real IoT IDS tracer; exact implemented/evaluated response semantics require primary-paper review. | It is not yet established whether this prior work resolves or narrows the HomeNet-AiSS response-policy question. | Proposed, not frozen: compare simple detector/action baselines against a contextual detector-consensus-aware response policy after literature review confirms meaningful comparators. | Proposed, not frozen: response-policy evaluation episodes with detector metrics, containment effectiveness, unnecessary-containment cost, and edge resource metrics after Plan 00-03/00-04 contracts. | COMP-0001 | NT-0001 | provisional |

## Evidence Links

| Evidence ref | Source type | Linked IDs | Link | Access date | Verification status |
|--------------|-------------|------------|------|-------------|---------------------|
| EVID-0001 | DOI / publisher landing page | P-0001, SR-20260814-001, GAP-0001 | https://doi.org/10.1016/j.adhoc.2013.04.014 | 2026-08-14 | bibliographic-identity-verified; primary-methodology-review-pending |

## Gate References

| Gate ref | Artifact | Status | Notes |
|----------|----------|--------|-------|
| LIT-GATE-00 | research/gates/literature-lock.json | pending | Skeleton gate; no literature lock approval. |
