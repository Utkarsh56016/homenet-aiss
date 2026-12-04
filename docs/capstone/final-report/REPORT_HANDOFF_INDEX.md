# Final report handoff index

## Read first

1. [HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md](HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md) — M5-complete engineering/results handoff
2. [TEAMMATE_FINAL_REPORT_HANDOFF.md](TEAMMATE_FINAL_REPORT_HANDOFF.md)
3. [EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md)
4. [ACCEPTANCE_MATRIX.md](ACCEPTANCE_MATRIX.md)
5. [FULL_SUITE_RESULTS.md](FULL_SUITE_RESULTS.md)
6. [FROZEN_ARTIFACT_INVENTORY.md](FROZEN_ARTIFACT_INVENTORY.md)
7. [M1 acceptance](../M1_AUTONOMOUS_DEFENCE_ACCEPTANCE.md)
8. [M2 acceptance](../M2_DECEPTION_ACCEPTANCE.md)
9. [M1/M2 integration report](../M1_M2_INTEGRATION_REPORT.md)
10. [M1/M2 gap-closure matrix](../M1_M2_GAP_CLOSURE_MATRIX.md)
11. [M1/M2 Stage-B authorization template](../M1_M2_STAGE_B_AUTHORIZATION_TEMPLATE.md)
12. [M1/M2 read-only Stage-B preflight](../M1_M2_STAGE_B_READ_ONLY_PREFLIGHT.md)

## Implementation and contracts

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [API_CONTRACTS.md](API_CONTRACTS.md)
- Source: `src/homenet_aiss/operational_v1/metrics.py`, `pipeline.py`,
  `runtime.py`, `service.py`, `contracts.py`, `store.py`, `cli.py`
- Capture/API source: `src/homenet_aiss/ingestion/sniffer.py` and
  `src/homenet_aiss/service/operational_api.py`

## Measurements and evidence

- [BENCHMARK_METHODOLOGY.md](BENCHMARK_METHODOLOGY.md)
- [BENCHMARK_RESULTS.md](BENCHMARK_RESULTS.md)
- `tables/observability_overhead.csv`
- `tables/frozen_artifact_inventory.csv`
- `figures/F12_observability_overhead.png` and `.pdf`
- `../m5/derived/live_l1_latency.svg` and `live_l1_integrity.svg`
- `../m5/derived/live_l1_summary.csv`
- `../m5/M5_GOVERNANCE_DECISION_20261205.md`
- `manifests/HN-AISS-BENCH-20261204-002-*`
- `manifests/HN-AISS-full-suite-sklearn190-final-20261204.txt`
- Durable raw archive: `evidence/final-observability/` (ignored raw files,
  tracked `README.md` and `SHA256SUMS`)

## Supported conclusions

- The operational backend has bounded, truthful rootless observability and
  replay/live source provenance labels.
- The synthetic overhead benchmark is reproducible and performance-only.
- Existing disposable Stage-A/B results remain preserved and scoped.
- Final S8 bridge action-layer evidence is sealed at
  `/home/mishaz/HN-AISS-S8-ACTION-20261204-ecc16223` (manifest
  `690df3162d13a869b860da875476bf2691be23458eaf70e4aaa9c73fa50b5f85`):
  authenticated BLOCK, 0/3 during apply, independent rollback, 3/3 recovery,
  namespace cleanup and host-baseline equality.
- The compatible test environment resolves the five scikit-learn version
  failures; 33 frozen artifact/workload failures remain.

## Explicit limitations

- Operational detector effectiveness is `NOT_VALIDATED`.
- Genuine detector-triggered containment is `NOT_VALIDATED`.
- The genuine live score selected `MONITOR`; the S8 request was an explicitly
  separate action-layer qualification and must not be relabelled as
  detector-triggered.
- Production enforcement remains inactive and `NOT_AUTHORIZED`.
- Canonical B6-B2 remains `NO-GO`.
- One Stage-A root-owned session JSON remains unreadable without operator read
  authority; it is not regenerated or substituted.
