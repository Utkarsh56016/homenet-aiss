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
| RQ3 | Candidate formulation, not frozen: Under a leakage-safe held-out attack-variant/family protocol, can confirmed malicious observations obtained through a controlled deception layer improve detector or response-policy performance without materially increasing benign false positives or false containment? | provisional | [P-0023, P-0024, P-0025, P-0026, P-0027, P-0028, P-0029, P-0030, P-0031, P-0032, P-0033] | [COMP-0026, COMP-0027, COMP-0028, COMP-0029, COMP-0030, COMP-0031, COMP-0032, COMP-0033, COMP-0034] | [GAP-0005] | PASS C narrows RQ3 away from broad deception-learning novelty; surviving research value appears to lie in the adaptation/evaluation protocol rather than honeypot deployment itself. |

## Candidate Hypotheses

| Hypothesis ID | Candidate hypothesis | Status | RQ refs | Evidence refs | Outcome |
|---------------|----------------------|--------|---------|---------------|---------|
| H1 | IF, AE, or IF+AE may differ in detection behavior under the locked IoT feature/schema contract. | provisional | RQ1 | [] | not_evaluated |
| H2 | Adding detector-reliability information may reduce benign containment or policy cost relative to matched contextual baselines without materially degrading attack-response effectiveness. | provisional | RQ2 | [EVID-0012, EVID-0013, EVID-0015, EVID-0016, EVID-0017, EVID-0019, EVID-0021] | not_evaluated |
| H3 | Using confirmed malicious/deception-derived observations through a separately defined adaptation component may improve held-out attack performance while keeping benign degradation within a predefined acceptable bound. | provisional | RQ3 | [EVID-0023, EVID-0024, EVID-0025, EVID-0026, EVID-0027, EVID-0028, EVID-0029, EVID-0030, EVID-0031, EVID-0032, EVID-0033] | not_evaluated |

## Candidate Contributions

| Contribution ID | Candidate contribution | Boundary | Status | Evidence refs | Novelty-threat refs | Comparator refs |
|-----------------|------------------------|----------|--------|---------------|---------------------|-----------------|
| C-PRIMARY | Candidate, not frozen: reproducible evaluation of contextual and detector-reliability-aware response under constrained home-IoT conditions against established risk/cost-aware baselines. | Primary candidate; no broad novelty claim for contextual risk-aware automated response. | provisional | [EVID-0012, EVID-0013, EVID-0014, EVID-0015, EVID-0016, EVID-0017, EVID-0018, EVID-0019, EVID-0020, EVID-0021, EVID-0022] | [NT-0001, NT-0011, NT-0012, NT-0013, NT-0014, NT-0015, NT-0016, NT-0017] | [COMP-0011, COMP-0012, COMP-0014, COMP-0015, COMP-0016, COMP-0020, COMP-0022, COMP-0023, COMP-0024, COMP-0025] |
| C-SECONDARY-1 | Lightweight per-device or per-device-class anomaly detection on resource-constrained edge hardware. | Secondary direction; PASS A narrows this to system-study baseline/resource evidence, not standalone detector-method novelty. | provisional | [EVID-0002, EVID-0003, EVID-0004, EVID-0005, EVID-0010, EVID-0011] | [NT-0002, NT-0003, NT-0004, NT-0005, NT-0009, NT-0010] | [COMP-0002, COMP-0003, COMP-0004, COMP-0005, COMP-0009, COMP-0010] |
| C-SECONDARY-2 | Candidate, not frozen: reproducible leakage-safe evaluation of deception-derived adversarial adaptation against held-out attack variants, including explicit benign degradation and normality-learning safety controls. | Secondary/gated direction; current classification is primarily SAFETY / EVALUATION CONTRIBUTION, with possible narrow mechanism novelty candidate only if later literature and experiment design justify it. | provisional | [EVID-0023, EVID-0024, EVID-0025, EVID-0026, EVID-0027, EVID-0028, EVID-0029, EVID-0030, EVID-0031, EVID-0032, EVID-0033] | [NT-0018, NT-0019, NT-0020, NT-0021, NT-0022, NT-0023, NT-0024] | [COMP-0026, COMP-0027, COMP-0028, COMP-0029, COMP-0030, COMP-0031, COMP-0032, COMP-0033, COMP-0034] |
| C-SECONDARY-3 | End-to-end edge systems/resource evaluation. | Supporting evaluation direction. | provisional | [] | [] | [] |

## Gap Chains

| Gap-chain ID | Claimed gap | Supporting papers | What prior work already does | Unresolved issue | Proposed HomeNet-AiSS response | Experiment that would test it | Status |
|--------------|-------------|-------------------|------------------------------|------------------|-------------------------------|-------------------------------|--------|
| GAP-0001 | Provisional response-policy gap candidate. | P-0001 | See literature matrix and nearest-work dossier. | Unknown until full paper review and bounded corpus review. | Proposed contextual detector-consensus-aware response-policy comparison. | Proposed response-policy evaluation under later locked experiment/evaluation contracts. | provisional |
| GAP-0002 | PASS A detector-method novelty narrowing. | P-0002, P-0003, P-0004, P-0005, P-0010, P-0011 | Prior work already covers per-device AE, online ensemble AE, IF resource efficiency, quantized AE, smart-home IF/LSTM-AE, and AE+IF hybrid anomaly detection. | Generic IF/AE/IF+AE combination is not presently defensible as standalone HomeNet-AiSS novelty; exact baseline/resource contract still unresolved. | Keep anomaly detection as a measured baseline/resource component feeding the system-level response-policy study. | Later locked RQ1 baseline/resource comparison under Plan 00-03/00-04 contracts; no model winner selected here. | provisional-narrowing |
| GAP-0003 | Dataset/benchmark design caution. | P-0006, P-0007, P-0008, P-0009 | Public IoT/IIoT datasets and reviews expose varied testbeds, labels, and evaluation limitations. | Public datasets cannot be silently treated as equivalent to HomeNet-AiSS live gateway traffic. | Plan 00-03 must lock exact dataset roles, mappings, splits, leakage rules, and public-to-live caveats. | Dataset/split/feature contract and evaluation protocol. | provisional |
| GAP-0004 | PASS B response-policy novelty narrowing. | P-0012, P-0013, P-0014, P-0015, P-0016, P-0017, P-0018, P-0019, P-0020, P-0021, P-0022 | Existing work already establishes broad risk-aware automated intrusion response, asset/service-aware response selection, response-cost-aware countermeasure selection, operational-disruption/QoS-aware response, closed-loop IoT/CPS/5G detection-and-mitigation systems, and uncertainty/safety-aware automated response in adjacent/direct domains. | No reviewed primary evidence has yet established detector consensus/disagreement directly controlling response severity in the HomeNet-AiSS-style A+V+D+C policy; explicit benign false-containment evaluation under constrained home-IoT edge conditions remains plausible but provisional. | Treat RQ2 as either a narrow reliability-gating mechanism question or a reproducible empirical evaluation contribution pending final literature synthesis. | Proposed, not frozen: P0 anomaly-only response, P1 contextual A+V+D response, P2 contextual A+V+D+C reliability-proxy response, and P3 interpretable cost-aware contextual response; no formulas, weights, thresholds, action-cost values, or policy semantics are frozen. | provisional-narrowing |
| GAP-0005 | PASS C deception/adaptation novelty narrowing. | P-0023, P-0024, P-0025, P-0026, P-0027, P-0028, P-0029, P-0030, P-0031, P-0032, P-0033 | Prior work establishes IoT honeypots, adaptive honeypots, attacker-interaction-driven honeypot behavior, adaptive deception placement/orchestration, continual IDS independent of honeypot feedback, honeypot-generated ML training, and deception plus automated containment/action selection. | The reviewed PASS C corpus did not verify the complete chain from detection/redirect to deception observation, confirmed malicious evidence, post-deployment detector or response-policy adaptation, leakage-safe held-out variant/family re-evaluation, and benign false-positive or false-containment safety check. | Treat RQ3 as a provisional safety/evaluation contribution around confirmed-evidence adaptation and leakage-safe re-evaluation, not broad deception-learning novelty. | Proposed, not frozen: B0 no adaptation; B1 threshold adaptation using confirmed malicious evidence; B2 attack-memory or secondary malicious classifier; B3 supervised malicious-classifier update/retraining; optional B4 continual-learning IDS baseline only if later scope justifies it. | provisional-narrowing |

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

## Provisional PASS C Conclusions

- IoT honeypot deployment and attacker telemetry collection are established prior art.
- Adaptive IoT honeypots are established prior art.
- Attacker-interaction-driven adaptation of honeypot behavior or engagement is established prior art.
- Adaptive deception placement/orchestration and response/action selection are established prior art.
- Continual, online, and adaptive IDS mechanisms exist independently of honeypot feedback.
- Honeypot-generated data has been used for ML training and detection pipelines.
- HomeNet-AiSS must not claim novelty merely for using IoT honeypots, making honeypots adaptive, using honeypot data for ML, performing continual/adaptive IDS, dynamically orchestrating deception, or combining deception with automated containment.
- In the reviewed and primary-verified PASS C corpus, no paper was verified as establishing the complete chain: detect, respond/redirect, deception observation, confirmed malicious evidence, post-deployment detector or response-policy adaptation, leakage-safe held-out variant/family re-evaluation, and benign false-positive or false-containment safety check.
- This is a bounded corpus finding only; it is not a universal first-system claim.
- RQ3 remains provisional. Its current research value appears to lie primarily in a safety/evaluation contribution, with possible narrow mechanism novelty only if later literature and experiment-contract work justify it.
- Publication-grade RQ3 design must distinguish initial training, initial evaluation, confirmed adversarial evidence, adaptation, and final evaluation on evidence not exposed during adaptation.
- Random sample holdout must not be described as a held-out attack variant.
- RQ3 evaluation must report adaptation benefit and possible degradation, potentially including recall/TPR change, precision/F1 change, benign FPR change, false-containment change where response is evaluated, catastrophic forgetting/prior-task degradation where applicable, adaptation cost/latency, and model or policy stability.
- Confirmed-malicious or deception-derived samples must not be blindly merged into trusted-benign normality training.

## Freeze-Readiness Register

| Record ID | Freeze-ready | Reason |
|-----------|--------------|--------|
| RQ1 | false | PASS A provides detector/resource comparator evidence, but RQ1 remains provisional and dependent on locked dataset/feature/evaluation contracts. |
| RQ2 | false | PASS B narrows broad response-policy novelty; detector-reliability gating, A+V+D+C equivalence, home-IoT comparability, and benign false-containment focus remain unresolved. |
| RQ3 | false | PASS C narrows broad deception/adaptation novelty, but RQ3 remains provisional; adaptation target, held-out unit, benign-degradation criterion, poisoning/trusted-label requirements, edge feasibility, and survival/defer disposition remain unresolved. |
| C-PRIMARY | false | PASS B contradicts broad contextual risk-aware automated-response novelty; surviving contribution wording remains provisional and dependent on final synthesis. |
| C-SECONDARY-1 | false | PASS A narrows standalone anomaly-detector novelty; retained role is provisional system-study baseline/resource evidence. |
| C-SECONDARY-2 | false | PASS C supports only a provisional safety/evaluation direction; broad deception-learning novelty is narrowed and leakage-safe experiment feasibility remains incomplete. |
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
| EVID-0023 | P-0023, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://www.nature.com/articles/s41598-025-33426-4; https://doi.org/10.1038/s41598-025-33426-4 | PASS C D3O-IIoT novelty threat; not honeypot-to-detector adaptation |
| EVID-0024 | P-0024, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1145/3558482.3590195; https://arxiv.org/abs/2305.06430 | PASS C HoneyIoT adaptive honeypot evidence |
| EVID-0025 | P-0025, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1145/3769011 | PASS C SAGE adaptive honeypot emulation evidence |
| EVID-0026 | P-0026, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1007/s10207-026-01221-5 | PASS C Q-Cowrie honeypot engagement adaptation evidence |
| EVID-0027 | P-0027, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://www.usenix.org/system/files/conference/usenixsecurity25/sec25cycle1-prepub-815-guan.pdf | PASS C coordinated IoT/smart-home deception evidence |
| EVID-0028 | P-0028, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1109/ACCESS.2022.3222715 | PASS C continual IDS comparator evidence |
| EVID-0029 | P-0029, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1109/ICC59461.2026.11587817; https://arxiv.org/abs/2603.00363 | PASS C IoT catastrophic-forgetting comparator evidence |
| EVID-0030 | P-0030, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1109/JIOT.2022.3167005; https://www.techrxiv.org/doi/10.36227/techrxiv.19210197 | PASS C online/adaptive IoT IDS evidence; method details PARTIAL |
| EVID-0031 | P-0031, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1109/ICOEI.2019.8862720 | PASS C honeypot-generated ML-training evidence; post-deployment adaptation not verified |
| EVID-0032 | P-0032, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1016/j.comcom.2023.11.023 | PASS C edge honeypot plus IDS/IPS evidence; online update not verified |
| EVID-0033 | P-0033, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1007/s11416-024-00545-x | PASS C honeypot-intelligence IDS evidence; static/pre-collected training unless stronger evidence is found |

## Gate References

| Gate ref | Status | Notes |
|----------|--------|-------|
| LIT-GATE-00 | pending | Final literature lock requires human scientific approval after bounded review. |
