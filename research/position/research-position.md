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
| RQ2 | Candidate formulation, not frozen: Under a resource-constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/consensus signal to contextual and cost-aware response reasoning reduce benign containment or unnecessary response while retaining comparable attack-response effectiveness? | provisional | [P-0001, P-0012, P-0013, P-0014, P-0015, P-0016, P-0017, P-0018, P-0019, P-0020, P-0021, P-0022] | [COMP-0011, COMP-0012, COMP-0014, COMP-0015, COMP-0016, COMP-0020, COMP-0022, COMP-0023, COMP-0024, COMP-0025] | [GAP-0004] | PASS B narrows RQ2 away from broad methodological novelty around contextual risk-aware automated response; surviving direction is a narrow reliability-gating question or reproducible empirical evaluation contribution, pending final synthesis. |
| RQ3 | Can confirmed adversarial/deception evidence improve detection or response on unseen held-out attack variants without materially increasing benign false-positive or false-containment rates? | provisional | [] | [] | [] | Survival depends on D-27 and Plan 00-05/00-06 gates. |

## Candidate Hypotheses

| Hypothesis ID | Candidate hypothesis | Status | RQ refs | Evidence refs | Outcome |
|---------------|----------------------|--------|---------|---------------|---------|
| H1 | IF, AE, or IF+AE may differ in detection behavior under the locked IoT feature/schema contract. | provisional | RQ1 | [] | not_evaluated |
| H2 | Adding detector-reliability information may reduce benign containment or policy cost relative to matched contextual baselines without materially degrading attack-response effectiveness. | provisional | RQ2 | [EVID-0012, EVID-0013, EVID-0015, EVID-0016, EVID-0017, EVID-0019, EVID-0021] | not_evaluated |
| H3 | Confirmed adversarial observations may improve held-out variant performance without unacceptable benign degradation. | provisional | RQ3 | [] | not_evaluated |

## Candidate Contributions

| Contribution ID | Candidate contribution | Boundary | Status | Evidence refs | Novelty-threat refs | Comparator refs |
|-----------------|------------------------|----------|--------|---------------|---------------------|-----------------|
| C-PRIMARY | Candidate, not frozen: reproducible evaluation of contextual and detector-reliability-aware response under constrained home-IoT conditions against established risk/cost-aware baselines. | Primary candidate; no broad novelty claim for contextual risk-aware automated response. | provisional | [EVID-0012, EVID-0013, EVID-0014, EVID-0015, EVID-0016, EVID-0017, EVID-0018, EVID-0019, EVID-0020, EVID-0021, EVID-0022] | [NT-0001, NT-0011, NT-0012, NT-0013, NT-0014, NT-0015, NT-0016, NT-0017] | [COMP-0011, COMP-0012, COMP-0014, COMP-0015, COMP-0016, COMP-0020, COMP-0022, COMP-0023, COMP-0024, COMP-0025] |
| C-SECONDARY-1 | Lightweight per-device or per-device-class anomaly detection on resource-constrained edge hardware. | Secondary direction; PASS A narrows this to system-study baseline/resource evidence, not standalone detector-method novelty. | provisional | [EVID-0002, EVID-0003, EVID-0004, EVID-0005, EVID-0010, EVID-0011] | [NT-0002, NT-0003, NT-0004, NT-0005, NT-0009, NT-0010] | [COMP-0002, COMP-0003, COMP-0004, COMP-0005, COMP-0009, COMP-0010] |
| C-SECONDARY-2 | Deception-assisted/adversarial-feedback adaptation using confirmed malicious evidence. | Secondary/gated direction; RQ3 survival pending. | provisional | [] | [] | [] |
| C-SECONDARY-3 | End-to-end edge systems/resource evaluation. | Supporting evaluation direction. | provisional | [] | [] | [] |

## Gap Chains

| Gap-chain ID | Claimed gap | Supporting papers | What prior work already does | Unresolved issue | Proposed HomeNet-AiSS response | Experiment that would test it | Status |
|--------------|-------------|-------------------|------------------------------|------------------|-------------------------------|-------------------------------|--------|
| GAP-0001 | Provisional response-policy gap candidate. | P-0001 | See literature matrix and nearest-work dossier. | Unknown until full paper review and bounded corpus review. | Proposed contextual detector-consensus-aware response-policy comparison. | Proposed response-policy evaluation under later locked experiment/evaluation contracts. | provisional |
| GAP-0002 | PASS A detector-method novelty narrowing. | P-0002, P-0003, P-0004, P-0005, P-0010, P-0011 | Prior work already covers per-device AE, online ensemble AE, IF resource efficiency, quantized AE, smart-home IF/LSTM-AE, and AE+IF hybrid anomaly detection. | Generic IF/AE/IF+AE combination is not presently defensible as standalone HomeNet-AiSS novelty; exact baseline/resource contract still unresolved. | Keep anomaly detection as a measured baseline/resource component feeding the system-level response-policy study. | Later locked RQ1 baseline/resource comparison under Plan 00-03/00-04 contracts; no model winner selected here. | provisional-narrowing |
| GAP-0003 | Dataset/benchmark design caution. | P-0006, P-0007, P-0008, P-0009 | Public IoT/IIoT datasets and reviews expose varied testbeds, labels, and evaluation limitations. | Public datasets cannot be silently treated as equivalent to HomeNet-AiSS live gateway traffic. | Plan 00-03 must lock exact dataset roles, mappings, splits, leakage rules, and public-to-live caveats. | Dataset/split/feature contract and evaluation protocol. | provisional |
| GAP-0004 | PASS B response-policy novelty narrowing. | P-0012, P-0013, P-0014, P-0015, P-0016, P-0017, P-0018, P-0019, P-0020, P-0021, P-0022 | Existing work already establishes broad risk-aware automated intrusion response, asset/service-aware response selection, response-cost-aware countermeasure selection, operational-disruption/QoS-aware response, closed-loop IoT/CPS/5G detection-and-mitigation systems, and uncertainty/safety-aware automated response in adjacent/direct domains. | No reviewed primary evidence has yet established detector consensus/disagreement directly controlling response severity in the HomeNet-AiSS-style A+V+D+C policy; explicit benign false-containment evaluation under constrained home-IoT edge conditions remains plausible but provisional. | Treat RQ2 as either a narrow reliability-gating mechanism question or a reproducible empirical evaluation contribution pending final literature synthesis. | Proposed, not frozen: P0 anomaly-only response, P1 contextual A+V+D response, P2 contextual A+V+D+C reliability-proxy response, and P3 interpretable cost-aware contextual response; no formulas, weights, thresholds, action-cost values, or policy semantics are frozen. | provisional-narrowing |

## Provisional PASS A Conclusions

- Combining Isolation Forest and Autoencoder methods, including hybrid or ensemble use on edge/smart-home IoT workloads, is not presently defensible as a standalone HomeNet-AiSS novelty claim.
- This is a literature finding narrowing candidate novelty, not a frozen HomeNet-AiSS contribution.
- RQ1, H1, C-SECONDARY-1, RQ2, RQ3, and the literature gate remain provisional/pending.

## Provisional PASS B Conclusions

- Broad risk-aware automated intrusion response is established prior art.
- Asset/service importance in response selection is established prior art.
- Response-cost-aware countermeasure selection is established prior art.
- Operational disruption and QoS-aware response are established prior art.
- Closed-loop IoT/CPS/5G detection-and-mitigation systems already exist.
- Uncertainty/safety-aware automated response exists in adjacent/direct domains.
- The reviewed corpus did not verify detector consensus/disagreement directly controlling response severity.
- Explicit benign false-containment evaluation under a constrained home-IoT edge setting remains a plausible unresolved question, but remains provisional.
- RQ2 must no longer be framed as broad methodological novelty around contextual risk-aware automated response.
- The surviving C-PRIMARY direction is currently best treated as either a narrow reliability-gating mechanism question or a reproducible empirical evaluation contribution, pending PASS C and final literature synthesis.

## Freeze-Readiness Register

| Record ID | Freeze-ready | Reason |
|-----------|--------------|--------|
| RQ1 | false | PASS A provides detector/resource comparator evidence, but RQ1 remains provisional and dependent on locked dataset/feature/evaluation contracts. |
| RQ2 | false | PASS B narrows broad response-policy novelty; detector-reliability gating, A+V+D+C equivalence, home-IoT comparability, and benign false-containment focus remain unresolved. |
| RQ3 | false | D-27 survival predicate not reviewed; Plan 00-05 owns full disposition proposal. |
| C-PRIMARY | false | PASS B contradicts broad contextual risk-aware automated-response novelty; surviving contribution wording remains provisional and dependent on final synthesis. |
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
| EVID-0012 | P-0012, RQ2, H2, C-PRIMARY, GAP-0004 | https://espace2.etsmtl.ca/id/eprint/13853/; https://doi.org/10.1109/TDSC.2016.2615622 | PASS B dynamic countermeasure novelty threat; method details PARTIAL |
| EVID-0013 | P-0013, RQ2, H2, C-PRIMARY, GAP-0004 | https://doi.org/10.1007/s10207-013-0222-9 | PASS B ARITO novelty threat |
| EVID-0014 | P-0014, RQ2, C-PRIMARY, GAP-0004 | https://doi.org/10.1016/j.future.2020.09.002 | PASS B autonomous CPS mitigation novelty threat; method details PARTIAL |
| EVID-0015 | P-0015, RQ2, H2, C-PRIMARY, GAP-0004 | https://doi.org/10.32604/cmc.2026.074274 | PASS B 5G-IoT uncertainty/safety-aware response novelty threat |
| EVID-0016 | P-0016, RQ2, H2, C-PRIMARY, GAP-0004 | https://doi.org/10.1109/MECO49872.2020.9134241 | PASS B IoT detection-and-mitigation comparator |
| EVID-0017 | P-0017, RQ2, H2, C-PRIMARY, GAP-0004 | https://doi.org/10.3233/JCS-2011-0436 | PASS B cost-sensitive IRS baseline evidence |
| EVID-0018 | P-0018, RQ2, C-PRIMARY, GAP-0004 | https://doi.org/10.1080/01969722.2017.1319693 | PASS B ACBIRS novelty threat; method details PARTIAL |
| EVID-0019 | P-0019, RQ2, H2, C-PRIMARY, GAP-0004 | https://arxiv.org/abs/2401.04792; https://doi.org/10.1016/j.cose.2024.104008 | PASS B embedded vehicle IRS comparator |
| EVID-0020 | P-0020, RQ2, C-PRIMARY, GAP-0004 | https://ceur-ws.org/Vol-3488/paper25.pdf | PASS B context-aware IoT/IIoT CVSS supporting risk evidence |
| EVID-0021 | P-0021, RQ2, H2, C-PRIMARY, GAP-0004 | https://doi.org/10.1002/int.22877 | PASS B detector-reliability evidence; response-severity gating not verified |
| EVID-0022 | P-0022, RQ2, C-PRIMARY, GAP-0004 | https://pure.qub.ac.uk/en/publications/a-model-free-approach-to-intrusion-response-systems/; https://doi.org/10.1016/j.jisa.2022.103150 | PASS B model-free IRS conceptual prior art |

## Gate References

| Gate ref | Status | Notes |
|----------|--------|-------|
| LIT-GATE-00 | pending | Final literature lock requires human scientific approval after bounded review. |
