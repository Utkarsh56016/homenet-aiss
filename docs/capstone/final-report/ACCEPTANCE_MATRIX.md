# Acceptance matrix

| Gate | Decision | Basis |
|---|---|---|
| API/runtime configuration binding | PASS | Shared explicit runtime, DB, model and state paths |
| Capture readiness reporting | PASS (engineering) | Explicit interface/auth/filter checks and B5 start barrier |
| Operational metrics | PASS (rootless) | Bounded counters, gauges, latency samples and UNKNOWN kernel values |
| Operator lifecycle | PASS (rootless) | Start/status/health/restart/stop/recovery tests |
| Model integrity | PASS (engineering) | Digest/schema/provenance verification |
| Rootless regression | PASS | 172 scoped rootless tests; 1 launcher safety test passes and 3 launcher cases are Torch-blocked |
| Full historical suite | BLOCKED | Isolated Torch run: 475 passed, 41 failed; 36 missing/integrity-invalid research artifacts and 5 scikit-learn 1.9.0-vs-1.9.1 pin failures |
| Stage-A live source | PASS, prior evidence | Corrective qualification evidence |
| BLOCK | PASS, scoped prior evidence | Clean static effect; watchdog interval separately INCONCLUSIVE |
| RATE_LIMIT | PASS, scoped prior evidence | Traffic effect and rollback evidence |
| Detector effectiveness | NOT_VALIDATED | No independent held-out operational dataset |
| Genuine detector-triggered containment | NOT_VALIDATED | Must not force anomaly/action |
| Production enforcement | NOT_AUTHORIZED | Worker inactive by default |
| B6-B2 canonical path | NO-GO | Frozen research decision |

