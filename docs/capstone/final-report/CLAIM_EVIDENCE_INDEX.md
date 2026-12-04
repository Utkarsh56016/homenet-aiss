# Claim-to-evidence index

| Claim | Implementation | Experiment/evidence | Decision | Safe report wording |
|---|---|---|---|---|
| Operational service restarts safely | `operator_runtime.py`, `operational_v1/service.py` | P0 rootless lifecycle tests and smoke | PASS | “The laptop service has owner-verified restart and bounded shutdown.” |
| Model artifact is traceable | `provisioning.py` | Sealed artifact SHA-256 and manifest | PASS | “The engineering model load is digest/schema/provenance checked.” |
| B5 source is bounded and qualified | Existing R3 Stage-A implementation | Corrective Stage-A evidence | PASS, scoped | “A bounded passive source was qualified in the disposable lab.” |
| Receiver BLOCK works | S8 nft backend | `/tmp/homenet-aiss-stageb-N9bHfv` | PASS, scoped | “Receiver-only BLOCK changed approved lab traffic and rolled back.” |
| Detector catches attacks | Operational IF artifact | No independent held-out data | NOT_VALIDATED | Do not claim detection effectiveness. |
| Autonomous containment works | Policy/action path | No valid detector-triggered action | NOT_VALIDATED | Do not claim autonomous response. |
| Production firewall protection exists | S8 worker | Worker inactive and unauthorized | NOT_AUTHORIZED | State enforcement is unavailable by default. |
| Operational detector effectiveness | `operational_v1/evaluation_workflow.py` | No independently sealed operational benign/held-out dataset | NOT_VALIDATED | The workflow fails closed and records the missing-evidence gate. |
| Deception interaction evidence | `deception/` provider and evidence store | Rootless loopback tests only | TESTED_ROOTLESS | Describe hashed interaction evidence, not an isolated honeypot qualification. |
| Real REDIRECT | `RedirectProposal` / `RedirectGateway` | No action-specific authorization or namespace qualification | NOT_AUTHORIZED | Report dry-run proposal semantics only. |
| M1/M2 final gap closure | `M1_M2_GAP_CLOSURE_MATRIX.md` and rootless tests | M1 Stage-B action-layer seal plus M2 rootless-only evidence | M1 PASS_ACTION_LAYER_ONLY / M2 BLOCKED | Report the kernel action result separately from detector and deception claims. |

## Final M1 Stage-B / M2 Stage-C qualification (2026-12-04)

The owner-authorized disposable Stage-B run at commit
`887a70472c8ad8d6355b9a6789a36009db4871a` is sealed at
`/home/mishaz/HN-AISS-M1-STAGE-B-20261204-a74kdq6w` and documented in
`docs/capstone/M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md`. BLOCK and
RATE_LIMIT are **PASS_ACTION_LAYER_ONLY** with exact owned-object watchdog
rollback and host-state equality. The detector correlation is
`NOT_OBSERVED`; no genuine detector-triggered containment or controller-crash
recovery is claimed. M2 is **BLOCKED** because the provider remains
loopback-only and the redirect executor remains dry-run.

