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

