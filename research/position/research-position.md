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
| RQ1 | How do retained anomaly-detection baselines, including IF, AE, and IF+AE/ensemble variants where still scientifically relevant, compare empirically in detection behavior and resource cost under the locked dataset/feature/evaluation contract? | provisional | [P-0002, P-0003, P-0004, P-0005, P-0010, P-0011] | [COMP-0002, COMP-0003, COMP-0004, COMP-0005, COMP-0009, COMP-0010] | [GAP-0002] | Reframed after PASS A as empirical baseline/resource comparison required by the system study, not presumed methodological novelty. |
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
| C-SECONDARY-1 | Lightweight per-device or per-device-class anomaly detection on resource-constrained edge hardware. | Secondary direction; PASS A narrows this to system-study baseline/resource evidence, not standalone detector-method novelty. | provisional | [EVID-0002, EVID-0003, EVID-0004, EVID-0005, EVID-0010, EVID-0011] | [NT-0002, NT-0003, NT-0004, NT-0005, NT-0009, NT-0010] | [COMP-0002, COMP-0003, COMP-0004, COMP-0005, COMP-0009, COMP-0010] |
| C-SECONDARY-2 | Deception-assisted/adversarial-feedback adaptation using confirmed malicious evidence. | Secondary/gated direction; RQ3 survival pending. | provisional | [] | [] | [] |
| C-SECONDARY-3 | End-to-end edge systems/resource evaluation. | Supporting evaluation direction. | provisional | [] | [] | [] |

## Gap Chains

| Gap-chain ID | Claimed gap | Supporting papers | What prior work already does | Unresolved issue | Proposed HomeNet-AiSS response | Experiment that would test it | Status |
|--------------|-------------|-------------------|------------------------------|------------------|-------------------------------|-------------------------------|--------|
| GAP-0001 | Provisional response-policy gap candidate. | P-0001 | See literature matrix and nearest-work dossier. | Unknown until full paper review and bounded corpus review. | Proposed contextual detector-consensus-aware response-policy comparison. | Proposed response-policy evaluation under later locked experiment/evaluation contracts. | provisional |
| GAP-0002 | PASS A detector-method novelty narrowing. | P-0002, P-0003, P-0004, P-0005, P-0010, P-0011 | Prior work already covers per-device AE, online ensemble AE, IF resource efficiency, quantized AE, smart-home IF/LSTM-AE, and AE+IF hybrid anomaly detection. | Generic IF/AE/IF+AE combination is not presently defensible as standalone HomeNet-AiSS novelty; exact baseline/resource contract still unresolved. | Keep anomaly detection as a measured baseline/resource component feeding the system-level response-policy study. | Later locked RQ1 baseline/resource comparison under Plan 00-03/00-04 contracts; no model winner selected here. | provisional-narrowing |
| GAP-0003 | Dataset/benchmark design caution. | P-0006, P-0007, P-0008, P-0009 | Public IoT/IIoT datasets and reviews expose varied testbeds, labels, and evaluation limitations. | Public datasets cannot be silently treated as equivalent to HomeNet-AiSS live gateway traffic. | Plan 00-03 must lock exact dataset roles, mappings, splits, leakage rules, and public-to-live caveats. | Dataset/split/feature contract and evaluation protocol. | provisional |

## Provisional PASS A Conclusions

- Combining Isolation Forest and Autoencoder methods, including hybrid or ensemble use on edge/smart-home IoT workloads, is not presently defensible as a standalone HomeNet-AiSS novelty claim.
- This is a literature finding narrowing candidate novelty, not a frozen HomeNet-AiSS contribution.
- RQ1, H1, C-SECONDARY-1, RQ2, RQ3, and the literature gate remain provisional/pending.

## Freeze-Readiness Register

| Record ID | Freeze-ready | Reason |
|-----------|--------------|--------|
| RQ1 | false | PASS A provides detector/resource comparator evidence, but RQ1 remains provisional and dependent on locked dataset/feature/evaluation contracts. |
| RQ2 | false | Only one tracer evidence chain exists; novelty threats unresolved. |
| RQ3 | false | D-27 survival predicate not reviewed; Plan 00-05 owns full disposition proposal. |
| C-PRIMARY | false | Nearest-work and contradiction review incomplete. |
| C-SECONDARY-1 | false | PASS A narrows standalone anomaly-detector novelty; retained role is provisional system-study baseline/resource evidence. |
| C-SECONDARY-2 | false | Deception/adaptation literature and leakage-safe experiment feasibility incomplete. |
| C-SECONDARY-3 | false | Edge/system evaluation comparators incomplete. |

## Evidence Links

| Evidence ref | Linked IDs | Source | Status |
|--------------|------------|--------|--------|
| EVID-0001 | P-0001, RQ2, H2, C-PRIMARY, GAP-0001 | https://doi.org/10.1016/j.adhoc.2013.04.014 | provisional tracer only |
| EVID-0002 | P-0002, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://arxiv.org/abs/1805.03409; https://doi.org/10.24432/C5RC8J | strong per-device AE baseline; exact split/methodology pending |
| EVID-0003 | P-0003, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://arxiv.org/abs/1802.09089; https://github.com/ymirsky/Kitsune-py | online ensemble-AE/edge-feasibility comparator |
| EVID-0004 | P-0004, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://doi.org/10.1109/JIOT.2024.3468950 | IF resource comparator; not direct IoT network-intrusion comparator |
| EVID-0005 | P-0005, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://doi.org/10.1186/s42400-023-00178-5; https://doi.org/10.24432/C5P338 | lightweight AE/resource comparator; preprocessing/split question pending |
| EVID-0006 | P-0006, GAP-0003 | https://doi.org/10.5281/zenodo.4743746 | dataset/design evidence |
| EVID-0007 | P-0007, GAP-0003 | https://doi.org/10.1109/ACCESS.2022.3165809 | dataset/design evidence |
| EVID-0008 | P-0008, GAP-0003 | https://research.unsw.edu.au/projects/toniot-datasets; https://doi.org/10.1109/ACCESS.2020.3022862 | dataset/design evidence |
| EVID-0009 | P-0009, GAP-0003 | https://arxiv.org/abs/2105.08096 | preprint/review background evidence |
| EVID-0010 | P-0010, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://doi.org/10.3390/fi17040179 | high-priority smart-home IF/LSTM-AE edge novelty threat |
| EVID-0011 | P-0011, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://doi.org/10.48084/etasr.15288 | high-priority AE+IF novelty threat |

## Gate References

| Gate ref | Status | Notes |
|----------|--------|-------|
| LIT-GATE-00 | pending | Final literature lock requires human scientific approval after bounded review. |
