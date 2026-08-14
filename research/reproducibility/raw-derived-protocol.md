# Raw And Derived Evidence Protocol

artifact_status: NON-FINAL
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

This protocol defines the Task 1 tracer boundary between raw evidence, derived outputs, failure evidence, and interpretation. It does not create experiment outputs.

## Raw Evidence

Raw evidence is append-only in practice. It must be stored separately from derived outputs and must not be manually edited to match expected conclusions.

Tracer raw schema ID: `RAW-RQ2-MATCHED-POLICY-EPISODE-001`

Required raw evidence categories for the matched P1/P2 episode:

- identity and pairing fields: `raw_record_id`, `experiment_id`, `attempt_id`, `episode_id`, `pairing_key`;
- dataset and contract refs: `dataset_id`, `mapping_ref`, `split_ref`, `feature_schema_ref`, `preprocessing_ref`, `model_config_ref`, `threshold_ref`, `policy_variant_ref`;
- detector fields: frozen detector decision, anomaly score reference, detector output reference, model agreement or detector consensus reliability-proxy reference where applicable;
- context fields: vulnerability-context input reference, device-importance input reference, approved context-source refs;
- policy fields: policy inputs reference, policy action, action vocabulary reference, policy cost/severity contract reference;
- label fields: canonical binary label and eligibility flags;
- timing fields: policy input available timestamp, policy decision emitted timestamp, clock source reference;
- resource/system fields: CPU/RAM/runtime observation references where collected;
- execution fields: command, stdout reference, stderr reference, exit status.

## Derived Outputs

Derived outputs are regenerable from preserved raw evidence plus analysis code and analysis configuration.

Tracer derived schema ID: `DER-RQ2-MATCHED-POLICY-METRICS-001`

Required derived output categories:

- metric JSON records;
- aggregate tables or CSV files;
- interval-estimate outputs where selected later;
- statistical-test outputs where selected later;
- plots and manuscript table candidates where generated later.

Every derived artifact must record:

- raw input refs;
- analysis code ref;
- analysis config ref;
- analysis version or Git commit;
- generation command;
- generated timestamp;
- status or undefined reason.

Do not manually edit a derived table and treat it as evidence.

## Failure And Rerun Preservation

Failed, invalid, contaminated, or aborted attempts must not be deleted or overwritten.

For a failed attempt preserve:

- experiment identity;
- immutable attempt identity;
- exact command;
- environment;
- stdout;
- stderr;
- failure reason;
- partial raw evidence refs where safe;
- status;
- exclusion or invalidity rationale.

A rerun must use a new immutable attempt identity under the parent experiment where supported, or a new experiment ID. The previous attempt remains traceable.

## Dirty Tree Policy

Publication-grade experiments should normally run from a clean tree.

If a dirty tree is allowed, the ledger must capture:

- dirty status;
- diff or patch artifact;
- rationale;
- provenance reference.

A dirty tree with no captured diff is invalid for publication-grade evidence.

## Paper Trace Chain

Every numerical result, figure, or table used in the manuscript must trace:

paper artifact -> derived output -> raw evidence -> experiment manifest -> config/code commit/dataset manifest.

Interpretation and notes must remain separate from factual raw and derived evidence. Paper conclusions must not overwrite measured evidence.

## Evidence Links

- `research/reproducibility/evidence-ledger-contract.json`
- `research/evaluation/metric-dictionary.json`
- `research/evaluation/evaluation-protocol.md`
- `research/gates/evaluation-readiness.json`

## Gate References

- `EVAL-GATE-00`
- `RAW-RQ2-MATCHED-POLICY-EPISODE-001`
- `DER-RQ2-MATCHED-POLICY-METRICS-001`
- `HN-AISS-<PHASE>-<YYYYMMDD>-<NNN>`
