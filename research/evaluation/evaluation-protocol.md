# Evaluation Protocol

artifact_status: NON-FINAL
contract_status: proposed_frozen
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

Plan 00-04 Task 2 defines the proposed evaluation, aggregation, statistical-decision, and ablation protocol before final outcomes exist. It does not run experiments, generate metrics, claim a detector or policy winner, support or reject a hypothesis, or approve the Phase 0 research gate.

## Matched Episode Tracer

Preserved tracer episode ID: `EVAL-EP-RQ2-MATCHED-P1-P2-001`

Preserved pairing key: `PAIR-RQ2-POLICY-MATCHED-001`

Tracer comparison:

- `POLICY-RQ2-P1-001`: contextual anomaly plus vulnerability plus device-importance policy (`A+V+D`).
- `POLICY-RQ2-P2-001`: contextual anomaly plus vulnerability plus device-importance plus non-calibrated detector-consensus/model-agreement reliability proxy (`A+V+D+C`).

Pairing means the same underlying frozen evaluation evidence, not merely the same dataset. Records must not be paired if they differ in scenario/group, flow/session group, model configuration, preprocessing, threshold, split role, or seed/run identity.

## Selection And Final-Test Boundary

The protocol references `SPLIT-IOT23-V2-PROPOSED-001` and the Plan 00-03 split/leakage contract:

- Training: learned preprocessing and model fitting only where the split contract permits it.
- Validation: model, threshold, reliability-proxy, and policy selection only where the split contract permits it.
- Final test or locked evaluation role: evaluation only after freeze.

Final-test evidence must not select preprocessing, features, model configuration, threshold, detector-consensus/model-agreement reliability proxy, policy parameters, ablations, statistical tests, response-utility assumptions, or adaptation mechanisms.

Any later statistical-protocol change must record rationale, impact assessment, methodology-change record, and whether final evidence had already been inspected. Tests must not be revised because p-values or effects are unfavorable.

## Metric Families

The complete Task 2 metric dictionary is in `research/evaluation/metric-dictionary.json`.

Detection metrics:

- `MET-DETECT-CONFUSION-COUNTS-001`
- `MET-DETECT-PRECISION-001`
- `MET-DETECT-RECALL-TRACE-001`
- `MET-DETECT-FPR-001`
- `MET-DETECT-F1-001`
- `MET-DETECT-PR-AUC-001`
- `MET-DETECT-ROC-AUC-001`

Response-policy metrics:

- `MET-POLICY-BENIGN-FALSE-CONTAIN-001`
- `MET-POLICY-BENIGN-INTERVENTION-001`
- `MET-POLICY-UNNECESSARY-ACTION-BURDEN-001`
- `MET-POLICY-ATTACK-CONTAIN-EFFECT-TRACE-001`
- `MET-POLICY-MISSED-CONTAINMENT-001`
- `MET-POLICY-DELAYED-CONTAINMENT-001`
- `MET-POLICY-DECISION-LATENCY-001`
- `MET-POLICY-ACTION-REQUEST-LATENCY-001`
- `MET-POLICY-ACTION-UTILITY-ERROR-UNRESOLVED-001`

Systems/resource metrics:

- `MET-SYSTEM-DETECTION-LATENCY-001`
- `MET-SYSTEM-END-TO-END-LATENCY-001`
- `MET-SYSTEM-THROUGHPUT-001`
- `MET-SYSTEM-CPU-UTILIZATION-001`
- `MET-SYSTEM-MEMORY-001`
- `MET-SYSTEM-QUEUE-DEPTH-001`
- `MET-SYSTEM-PACKET-DROP-001`
- `MET-SYSTEM-FLOW-LOSS-RATE-001`
- `MET-SYSTEM-STORAGE-GROWTH-001`
- `MET-SYSTEM-EVENT-PROCESSING-RATE-001`
- `MET-SYSTEM-JETSON-FEASIBILITY-001`

Accuracy is not retained as a required Task 2 metric because class imbalance and response-burden interpretation make it insufficient without a separately justified role.

## Aggregation Hierarchy

Supported aggregation levels are:

- micro aggregation: pool eligible counts before rate computation;
- macro aggregation: compute subgroup metrics first, then average defined subgroup values;
- per-device;
- per-device-class;
- per-attack-family;
- per-dataset;
- per-run/seed.

Macro averages must list contributing units and undefined units. A device, family, dataset, or run with no eligible denominator is reported as undefined/not-applicable and is not silently converted to zero.

Rates from unequal denominators must not be averaged silently. Count-pooled micro values and equal-unit macro values answer different questions and must be labeled distinctly.

## Response-Utility Boundary

Attack/benign labels are not unique response-action ground truth. Attack labels may define eligibility for detection and attack-effectiveness metrics, but a malicious label alone must not assert that `BLOCK_CONTAIN` or `REDIRECT` is the single objectively correct action.

Current action handling:

- `MONITOR`: observation only.
- `RATE_LIMIT`: intervention; containment effectiveness depends on approved attack/action semantics and is not automatically equivalent to `BLOCK_CONTAIN`.
- `BLOCK_CONTAIN`: containment action under the scientific action vocabulary.
- `REDIRECT`: containment or analysis action only when the approved action semantics mark it applicable.

Any response-utility or action-cost comparison must reference `POLICY-COST-SEVERITY-001`. Numeric costs, severity weights, and correct-action utility remain unresolved.

## Latency Boundaries

Latency metrics must keep timestamp boundaries distinct:

- detection latency: feature vector available -> detector output available;
- decision latency: policy input available -> policy action decision emitted;
- action-request latency: policy decision emitted -> actuator/action request submitted;
- enforcement latency: action request accepted -> enforcement confirmed, deferred to later implementation;
- end-to-end mitigation latency: approved episode start -> approved mitigation end, only if boundaries are identical across compared systems.

Negative latencies, reversed timestamps, missing timestamps, and incompatible clock domains are invalid and must not be accepted.

## Resource Aggregation

Resource metrics must record:

- sample interval;
- monitoring tool/source;
- warm-up interval;
- steady-state interval;
- aggregation per experiment/run;
- mean, median, quantiles, and max/peak where meaningful;
- missing sample count;
- monitor failure status.

Load points and operating-envelope thresholds remain unresolved. Traffic rate, packet rate, flow rate, and event processing rate are distinct and must declare units.

## Statistical Decision Protocol

Statistical choices must be selected before final outcome inspection and according to outcome type, aggregation unit, pairing, sample structure, assumption evidence, repeated-run structure, and comparison family.

Decision tree interface:

1. Validate pairing.
   - If pairs are invalid, do not use paired tests; record invalid pairing and choose an approved independent or descriptive-only path later.
2. Identify outcome type.
   - Paired binary decisions may support a paired binary comparison branch such as McNemar where assumptions hold.
   - Paired continuous measurements may support paired-difference procedures such as paired t-test or Wilcoxon signed-rank where assumptions and sample size justify them.
   - Paired rates/aggregates require the independent unit and denominator structure to be explicit before any inferential branch is selected.
   - Repeated stochastic runs require run/seed structure to be modeled or aggregated without pseudo-replication.
   - Multi-model or multi-policy comparison families require predeclared family membership and multiplicity handling where inferential claims are made.
   - Non-independent subgroup observations require grouping-aware analysis or descriptive-only reporting.
3. Check assumptions before branch selection.
4. Record branch, rationale, rejected branches, and unresolved assumptions before final-test outcome inspection.

No exact test, bootstrap method, or multiplicity correction is frozen in Task 2 solely because it is familiar or listed as an option.

## Assumption Checks

Before selecting a statistical branch, record:

- pairing validity;
- independent evaluation unit;
- binary/count/continuous nature;
- denominator structure;
- zero inflation;
- heavy tails/outliers;
- distribution of paired differences where relevant;
- minimum usable paired sample count;
- repeated-run/seed structure;
- subgroup non-independence;
- missing/failed/invalid/contaminated run handling.

A normality-test p-value alone is not mechanical proof of normality or non-normality. Graphical, descriptive, robust, and domain evidence should be recorded where appropriate.

## Confidence Intervals

Interval estimates are required for primary comparative results where meaningful.

Task 2 status:

- confidence level: unresolved pending human scientific review;
- paired vs unpaired interval method: unresolved pending statistical branch;
- bootstrap strategy: unresolved;
- bootstrap/resampling unit: must respect the independent unit, pairing, and grouping.

Do not bootstrap individual flows when the true independent unit is scenario, device, or run unless the protocol explicitly justifies that choice. Avoid pseudo-replication.

## Effect Sizes

Effect sizes are required where applicable.

Candidate effect-size families:

- paired binary outcomes: paired proportion difference or an approved odds-type paired effect;
- continuous outcomes: mean paired difference, median paired difference, or standardized effect only when interpretable;
- rates/aggregates: raw-unit difference and relative change where denominators and aggregation units support interpretation.

Do not force one generic effect size across binary and continuous outcomes. Raw-unit effects are preferred when they are more interpretable.

## Multiplicity

Comparison families must be declared before final outcomes.

Proposed families:

- PRIMARY: unresolved pending human scientific review.
- SECONDARY: detector family comparisons, policy comparisons, and core resource outcomes not chosen as primary.
- EXPLORATORY: broad ablations, subgroup diagnostics, and conditional RQ3/deception/adaptation analyses.

Multiplicity handling may be required for multiple detector pairwise comparisons, multiple policy pairwise comparisons, multiple primary outcomes, and multiple ablations. Exact correction method is unresolved and must not be selected after results.

Descriptive metrics do not automatically require multiplicity correction unless used for inferential claims.

## Missing, Failed, Invalid, And Empty Cases

Failed, invalid, contaminated, or aborted runs must remain in the evidence ledger.

Aggregation behavior:

- missing run: preserve missing status; do not impute favorable performance;
- failed run: exclude from metric aggregation only with recorded rationale, include in reliability/feasibility accounting, and rerun under new attempt ID if rerun is approved;
- invalid run: preserve invalidity reason and exclude from inferential analysis unless an approved repair rule applies;
- contaminated run: preserve contamination evidence and exclude from final claims unless explicitly approved otherwise;
- aborted run: preserve status and partial evidence where safe;
- partial evidence: preserve raw evidence and mark derived outputs incomplete.

Empty or one-run cases:

- zero eligible observations: undefined/not-applicable;
- one eligible observation: descriptive-only unless the metric is a single-unit diagnostic;
- one paired observation: insufficient for inferential paired testing;
- zero successful runs: no aggregate performance claim;
- one successful run: descriptive-only unless the approved claim is explicitly single-run feasibility;
- missing subgroup: report missing/undefined subgroup, not zero.

Do not fabricate confidence intervals, p-values, or favorable performance for insufficient evidence.

## Precision And Tied Results

Machine precision and presentation precision are separate.

- Raw calculations preserve full stored precision.
- Rounding is presentation-only.
- Rounded values must not feed statistical tests.
- Stable reporting order for ties may use declared comparator order or stable IDs.
- Stable ordering must not imply a winner when values are equal or indistinguishable at reported precision.

## Manuscript Claim Linkage

Later claim examples and required evidence:

- "reduced benign false containment" requires paired comparator, metric definition, effect estimate, interval where meaningful, experiment IDs, and raw/derived refs.
- "significantly reduced" requires an approved inferential statistical result.
- "lower" may be descriptive if clearly presented as observed under evaluated conditions.

No claims are made in Task 2.

## Evidence Links

- `research/evaluation/metric-dictionary.json`
- `research/evaluation/ablation-matrix.json`
- `research/reproducibility/evidence-ledger-contract.json`
- `research/reproducibility/raw-derived-protocol.md`
- `research/gates/evaluation-readiness.json`
- `research/contracts/split-leakage-contract.json`
- `research/contracts/model-threshold-policy-contract.json`

## Gate References

- `EVAL-GATE-00`
- `EXP-GATE-00`
- `SPLIT-IOT23-V2-PROPOSED-001`
- `THR-RQ1-RQ2-VALIDATION-001`
- `POLICY-RQ2-P0-001`
- `POLICY-RQ2-P1-001`
- `POLICY-RQ2-P2-001`
- `POLICY-RQ2-P3-001`
- `REL-RQ2-MODEL-AGREEMENT-001`
- `POLICY-COST-SEVERITY-001`

## Status Separation

Engineering acceptance means this protocol passed its file and validation checks. It does not establish research-gate approval, hypothesis support, scientific validation, publication evidence, or paper claim validation.
