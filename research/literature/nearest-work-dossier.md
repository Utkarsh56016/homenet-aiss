# HomeNet-AiSS Nearest-Work Dossier

artifact_status: NON-FINAL
claim_status: provisional
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

## Nearest Prior Work Register

| Nearest-work ID | Paper refs | Why it may be near | What it already does | Difference to investigate | Status |
|-----------------|------------|--------------------|----------------------|---------------------------|--------|
| NW-0001 | P-0001 | Real IoT IDS in a constrained IoT network setting. | Implements/evaluates an IoT IDS according to DOI/publisher metadata; primary-method details pending. | Whether it includes or resolves contextual detector-consensus-aware response-policy evaluation for home IoT gateway constraints. | provisional-tracer |
| NW-0002 | P-0002 | Strong per-device deep-autoencoder IoT anomaly baseline. | Uses per-device benign-normality AE anomaly detection for IoT botnet traffic according to verified arXiv/UCI evidence. | Whether HomeNet-AiSS uses AE only as a baseline/resource component rather than novelty. | provisional-pass-a |
| NW-0003 | P-0003 | Online unsupervised ensemble-autoencoder NIDS with edge/resource feasibility. | Uses online unsupervised ensemble AEs and incremental network-channel statistics. | Whether HomeNet-AiSS can distinguish response-policy contribution from existing online edge NIDS detection. | provisional-pass-a |
| NW-0004 | P-0010 | Smart-home edge anomaly detection using IF and LSTM-AE. | Publisher record supports smart-home anomaly detection, IF, LSTM-AE, and edge deployment framing. | Whether HomeNet-AiSS novelty must move away from IF/AE smart-home anomaly detection toward response-policy evaluation. | high-priority-threat |
| NW-0005 | P-0011 | Hybrid AE+IF IoT anomaly detection. | Publisher record supports AE feature extraction combined with IF anomaly identification. | Whether generic AE+IF combination claims must be discarded as standalone novelty. | high-priority-threat |

## Meaningful Comparator Register

| Comparator ID | Based on | Comparator candidate | What it tests | Status |
|---------------|----------|---------------------|---------------|--------|
| COMP-0001 | P-0001, GAP-0001 | Prior-IoT-IDS response/detection baseline, exact operationalization pending primary-paper review. | Whether HomeNet-AiSS adds measurable response-policy value beyond existing IoT IDS behavior. | provisional |
| COMP-0002 | P-0002 | Per-device deep-autoencoder anomaly baseline. | RQ1 empirical AE baseline/resource behavior under locked feature/dataset contract. | provisional-pass-a |
| COMP-0003 | P-0003 | Online ensemble-autoencoder NIDS comparator. | RQ1 ensemble-AE/online detection and edge feasibility comparison. | provisional-pass-a |
| COMP-0004 | P-0004 | Discretized Isolation Forest resource-efficiency comparator. | IF algorithm/resource comparison, with limitation that iPhone edge-sensor benchmarks are not direct IoT network intrusion. | provisional-pass-a |
| COMP-0005 | P-0005 | Quantized autoencoder resource comparator. | Lightweight AE/Raspberry-Pi/resource comparison and benign-normality precedent. | provisional-pass-a |
| COMP-0006 | P-0006 | IoT-23 dataset/design comparator. | Dataset role, label, hash, and mapping candidate for Plan 00-03; not detector-model comparator. | provisional-pass-a |
| COMP-0007 | P-0007 | Edge-IIoTset dataset/design comparator. | Dataset/testbed role candidate for Plan 00-03; not detector-model comparator. | provisional-pass-a |
| COMP-0008 | P-0008 | ToN_IoT dataset/design comparator. | Dataset/testbed role candidate for Plan 00-03; not detector-model comparator. | provisional-pass-a |
| COMP-0009 | P-0010 | Smart-home IF/LSTM-AE edge anomaly comparator. | High-priority comparator/threat for edge smart-home anomaly detection; no response-policy inference. | high-priority-threat |
| COMP-0010 | P-0011 | Hybrid AE feature extraction plus IF anomaly-identification comparator. | High-priority comparator/threat to generic AE+IF combination novelty. | high-priority-threat |

## Contradiction Register

| Contradiction ID | Paper refs | Claim affected | Contradiction / narrowing evidence | Resolution status |
|------------------|------------|----------------|------------------------------------|-------------------|
| CONTRA-0001 | pending | C-PRIMARY | No contradiction recorded yet; broad review not conducted. | unresolved |
| CONTRA-0002 | P-0002, P-0003, P-0010, P-0011 | C-SECONDARY-1 | PASS A contradicts any framing that per-device AE, ensemble AE, smart-home IF/LSTM-AE, or AE+IF hybrid anomaly detection is standalone HomeNet-AiSS novelty. | preserve-as-narrowing |

## Overlap Register

| Overlap ID | Paper refs | HomeNet-AiSS element overlapped | Prior-work overlap | Required reconciliation |
|------------|------------|-------------------------------|--------------------|-------------------------|
| OVERLAP-0001 | P-0001 | Edge/resource-constrained IoT IDS foundation | SVELTE overlaps the general IoT IDS/edge-constrained detection space. | Determine whether response-policy, contextual-risk, detector-consensus, and home-gateway dimensions remain distinct. |
| OVERLAP-0002 | P-0002 | Per-device benign-normality AE learning | N-BaIoT overlaps per-device deep-AE anomaly detection and benign-normality learning. | RQ1 should treat AE as baseline/resource comparison, not presumed novelty. |
| OVERLAP-0003 | P-0003 | Online ensemble-autoencoder NIDS | Kitsune overlaps online unsupervised NIDS and edge-feasible ensemble AE detection. | Avoid smart-home/device-specific wording unless primary paper supports it. |
| OVERLAP-0004 | P-0004, P-0005 | Lightweight edge anomaly detection | DIF and QAE overlap lightweight IF/AE resource-efficiency claims. | Preserve platform/dataset limitations before comparator selection. |
| OVERLAP-0005 | P-0010, P-0011 | IF/AE combination in smart-home/IoT anomaly detection | Recent work overlaps IF+AE/hybrid edge/smart-home anomaly framing. | Remove standalone IF+AE novelty framing. |
| OVERLAP-0006 | P-0006, P-0007, P-0008, P-0009 | Dataset/benchmark and evaluation design | Public datasets/reviews overlap dataset selection and evaluation methodology concerns. | Plan 00-03 must define roles/mappings/splits explicitly. |

## Novelty-Threat Register

| Novelty-threat ID | Paper refs | Candidate contribution affected | Threat | Status |
|-------------------|------------|---------------------------------|--------|--------|
| NT-0001 | P-0001 | C-PRIMARY, C-SECONDARY-1 | Prior IoT IDS systems may already include detection and response behavior that narrows the candidate contribution. | unresolved-pending-primary-review |
| NT-0002 | P-0002 | C-SECONDARY-1, RQ1 | Strong novelty threat to per-device benign-normality AE claims. | accepted-pass-a |
| NT-0003 | P-0003 | C-SECONDARY-1, RQ1 | Strong novelty threat to online ensemble-autoencoder edge NIDS claims. | accepted-pass-a |
| NT-0004 | P-0004 | C-SECONDARY-1, RQ1 | Strong novelty threat to lightweight/resource-efficient IF claims, with non-network edge-sensor benchmark limitation. | accepted-pass-a |
| NT-0005 | P-0005 | C-SECONDARY-1, RQ1 | Strong novelty threat to lightweight AE/resource and benign-normality claims; preprocessing/split question remains. | accepted-pass-a |
| NT-0006 | P-0006, P-0007, P-0008, P-0009 | RQ1, C-SECONDARY-3 | Dataset/testbed literature threatens simplistic public-to-live benchmark assumptions. | accepted-pass-a |
| NT-0009 | P-0010 | RQ1, C-SECONDARY-1 | High-priority novelty threat to edge/smart-home IF/LSTM-AE anomaly detection claims. | accepted-pass-a |
| NT-0010 | P-0011 | RQ1, C-SECONDARY-1 | High-priority novelty threat to generic AE+IF-combination claims. | accepted-pass-a |

## Residual Literature Uncertainty Register

| Uncertainty ID | Affected IDs | Uncertainty | Potential impact | Status |
|----------------|--------------|-------------|------------------|--------|
| RU-0001 | RQ1, RQ2, RQ3, C-PRIMARY | Broad D-01 corpus has not yet been reviewed under the supervised workflow. | Could change RQs, hypotheses, comparators, contribution boundaries, or RQ3 survival. | blocking |
| RU-0002 | RQ1, H1, C-SECONDARY-1 | PASS A narrows anomaly-detector novelty, but exact baselines, resources, datasets, and feature schemas remain unresolved. | RQ1 should be framed as empirical baseline/resource comparison required by the system study. | blocking-until-contract |
| RU-0003 | RQ2, C-PRIMARY | PASS A does not address contextual risk fusion, detector-consensus-aware response, false-positive/action-cost, or response-policy novelty. | PASS B is required before primary contribution can be assessed. | blocking |
| RU-0004 | RQ3, C-SECONDARY-2 | PASS A does not address deception/adaptation. | PASS C and Plan 00-05 are required before RQ3 survival/defer proposal. | blocking |

## Evidence Links

| Evidence ref | Linked IDs | Source | Status |
|--------------|------------|--------|--------|
| EVID-0001 | P-0001, NW-0001, COMP-0001, GAP-0001, NT-0001 | https://doi.org/10.1016/j.adhoc.2013.04.014 | bibliographic identity verified; scientific interpretation pending |
| EVID-0002 | P-0002, NW-0002, COMP-0002, GAP-0002, NT-0002 | https://arxiv.org/abs/1805.03409; https://doi.org/10.24432/C5RC8J | verified PASS A evidence; detailed split/methodology pending |
| EVID-0003 | P-0003, NW-0003, COMP-0003, GAP-0002, NT-0003 | https://arxiv.org/abs/1802.09089; https://github.com/ymirsky/Kitsune-py | verified PASS A evidence; exact dataset/deployment interpretation pending |
| EVID-0004 | P-0004, COMP-0004, GAP-0002, NT-0004 | https://doi.org/10.1109/JIOT.2024.3468950 | verified bibliographic evidence; not direct IoT network-intrusion comparator |
| EVID-0005 | P-0005, COMP-0005, GAP-0002, NT-0005 | https://doi.org/10.1186/s42400-023-00178-5; https://doi.org/10.24432/C5P338 | verified PASS A evidence; preprocessing/split question pending |
| EVID-0006 | P-0006, COMP-0006, GAP-0003 | https://doi.org/10.5281/zenodo.4743746 | verified dataset evidence |
| EVID-0007 | P-0007, COMP-0007, GAP-0003 | https://doi.org/10.1109/ACCESS.2022.3165809 | verified dataset/design evidence |
| EVID-0008 | P-0008, COMP-0008, GAP-0003 | https://research.unsw.edu.au/projects/toniot-datasets; https://doi.org/10.1109/ACCESS.2020.3022862 | verified dataset/design evidence |
| EVID-0009 | P-0009, GAP-0003 | https://arxiv.org/abs/2105.08096 | preprint/review background evidence |
| EVID-0010 | P-0010, NW-0004, COMP-0009, GAP-0002, NT-0009 | https://doi.org/10.3390/fi17040179 | high-priority PASS A novelty threat; no response-policy inference |
| EVID-0011 | P-0011, NW-0005, COMP-0010, GAP-0002, NT-0010 | https://doi.org/10.48084/etasr.15288 | high-priority PASS A novelty threat; no contextual-risk/response inference |

## Gate References

| Gate ref | Status | Notes |
|----------|--------|-------|
| LIT-GATE-00 | pending | Nearest-work dossier is not sufficient for lock approval. |
