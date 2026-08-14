# Evaluation Protocol

artifact_status: NON-FINAL
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

Plan 00-04 Task 1 defines one matched response-policy evaluation tracer. It is a schema illustration and does not run an experiment, generate metrics, claim a winner, support or reject a hypothesis, or approve the Phase 0 research gate.

## Matched Episode Tracer

Tracer episode ID: `EVAL-EP-RQ2-MATCHED-P1-P2-001`

Tracer comparison:

- `POLICY-RQ2-P1-001`: contextual anomaly plus vulnerability plus device-importance policy (`A+V+D`).
- `POLICY-RQ2-P2-001`: contextual anomaly plus vulnerability plus device-importance plus non-calibrated detector-consensus/model-agreement reliability proxy (`A+V+D+C`).

The tracer compares P1 and P2 on the same frozen evaluation unit. It does not state that P2 is better and does not set final RQ2 metric priority.

Pairing key: `PAIR-RQ2-POLICY-MATCHED-001`

The pairing key includes dataset, mapping, split, split role, feature schema, preprocessing, detector/model configuration, threshold, scenario or group, session or flow group, device or class, binary label, applicable attack-family/variant, and seed/run identity. It excludes policy variant, derived metric value, and interpretation. Records must not be paired merely because they belong to the same dataset.

## Selection And Final-Test Boundary

The tracer references `SPLIT-IOT23-V2-PROPOSED-001` and preserves the Plan 00-03 split/leakage contract:

- Training: learned preprocessing and model fitting only where the split contract permits it.
- Validation: model, threshold, reliability-proxy, and policy selection only where the split contract permits it.
- Final test or locked evaluation role: evaluation only after freeze.

Final-test evidence must not select preprocessing, features, model configuration, threshold, detector-consensus/model-agreement reliability proxy, policy parameters, ablations, statistical tests, response-utility assumptions, or adaptation mechanisms.

## Metric Tracer

Task 1 defines only three tracer metrics:

- `MET-DETECT-RECALL-TRACE-001`: detection recall / TPR.
- `MET-POLICY-ATTACK-CONTAIN-EFFECT-TRACE-001`: attack-containment effectiveness.
- `MET-SYSTEM-DECISION-LATENCY-TRACE-001`: decision latency.

All formulas, denominators, undefined behavior, empty-input behavior, precision/reporting behavior, raw evidence fields, and derived fields are defined in `research/evaluation/metric-dictionary.json`.

Denominator safety:

- Detection recall uses eligible malicious evaluation units as the denominator.
- Attack-containment effectiveness uses eligible attack evaluation units with applicable response-action semantics as the denominator.
- Decision latency uses timed policy evaluation units with valid start/end timestamps as the denominator.

If a denominator is zero or applicability criteria are unmet, the derived record must use an undefined/not-applicable status. It must not fabricate zero performance.

## Response-Utility Boundary

Attack/benign labels are not unique response-action ground truth. Attack labels may define eligibility for detection and attack-effectiveness metrics, but a malicious label alone must not assert that `BLOCK_CONTAIN` or `REDIRECT` is the single objectively correct action.

Any response-utility or action-cost comparison must reference `POLICY-COST-SEVERITY-001`, whose numeric values and utility semantics remain unresolved pending later approval.

## Statistical Interface

Task 1 establishes only the statistical-decision interface. Task 2 owns the full statistical decision tree.

The eventual statistical protocol must record, before viewing favorable final outcomes:

- comparison family;
- pairing structure;
- aggregation unit;
- data type and sample structure;
- assumption checks;
- interval-estimate procedure;
- effect-size procedure where appropriate;
- missing/failed-run handling;
- multiplicity handling where appropriate.

No statistical test, bootstrap method, or multiplicity correction is selected in Task 1 merely for convenience.

## Evidence Links

- `research/evaluation/metric-dictionary.json`
- `research/reproducibility/evidence-ledger-contract.json`
- `research/reproducibility/raw-derived-protocol.md`
- `research/gates/evaluation-readiness.json`
- `research/contracts/split-leakage-contract.json`
- `research/contracts/model-threshold-policy-contract.json`

## Gate References

- `EVAL-GATE-00`
- `EXP-GATE-00`
- `SPLIT-IOT23-V2-PROPOSED-001`
- `PREPROC-FS-IOT23-ZEEK-FLOW-V1-001`
- `THR-RQ1-RQ2-VALIDATION-001`
- `POLICY-RQ2-P1-001`
- `POLICY-RQ2-P2-001`
- `REL-RQ2-MODEL-AGREEMENT-001`
- `POLICY-COST-SEVERITY-001`

## Status Separation

Engineering acceptance means this tracer passed its file and validation checks. It does not establish research-gate approval, hypothesis support, scientific validation, publication evidence, or paper claim validation.
