# M0–M4 final backend integration acceptance

**Run date:** 2026-12-04
**Branch:** `feat/issue16-operational-complete`
**Baseline:** `1f02acc55c391d7869f5b3010e5c3c1be841dd48`
**Scope:** Linux x86_64, rootless engineering verification plus previously sealed disposable Stage-A/B/C evidence. No new privileged experiment was executed.

## Decision

**`PARTIAL — ACTIVE_BACKEND_PASS_WITH_GOVERNED_RESEARCH_AND_LIVE_LIMITATIONS`**

The active M0–M4 backend path is passing in the compatible test environment: FastAPI/CLI and SQLite persistence, the bounded operational runtime, genuine 18-feature IF scoring, policy proposals, typed simulated action receipts, M2 evidence correlation, M3 fail-closed governance, and the M4 digest-sealed lifecycle ledger. The final focused gate is 86 passing tests after the bounded/idempotent runtime shutdown repair, cross-component harness and worker-recovery test.

The repository-wide suite is not green: 33 tests remain blocked by unavailable or integrity-invalid governed historical research artifacts/workloads. Those failures are preserved and are not converted to skips or regenerated data. The canonical 115-feature B6-B2 gate remains NO-GO; detector effectiveness and genuine detector-triggered containment remain NOT_VALIDATED; production enforcement remains NOT_AUTHORIZED.

## Evidence boundaries

- Stage-A passive source: `R3-STAGE-A-20261204-gzlkqklc`, sealed outside Git at `/home/mishaz/HN-AISS-M1-M2-STAGE-A-20261204-gzlkqklc`, manifest `12848e0661e6b888ddc172de9bb79e82a37333627150aa1fbdcd5fe749c5e4e4`.
- Stage-B action layer: `/home/mishaz/HN-AISS-M1-STAGE-B-20261204-a74kdq6w`; BLOCK and RATE_LIMIT are scoped action-layer results only. The controller death interval is INCONCLUSIVE.
- Stage-C deception/DNAT: `/home/mishaz/HN-AISS-M2-STAGE-C-20261204-puzzl7cv`, manifest `7cebe9ce7b3e55cea8610414ecc4c4296726a524a0017ea271be599de12d3236`.
- M3/M4 rootless evidence: `M3_M4_ROOTLESS_EVIDENCE_20261204.json` and the acceptance reports in this directory.
- Historical raw logs and ignored host-specific evidence remain under `evidence/final-observability/`; `SHA256SUMS` is the integrity index.

## Gate matrix

| Gate | Result | Claim boundary |
|---|---|---|
| M0 API, CLI, SQLite, restart, provenance, metrics | PASS (rootless) | No production capacity claim |
| M0 bounded queue and shutdown lifecycle | PASS (rootless) | Runtime is non-enforcing |
| M1 packet→18-feature→IF→policy→simulated receipt | PASS (engineering) | Not canonical N-BaIoT; no attack efficacy |
| M1 BLOCK/RATE_LIMIT kernel action layer | PASS (scoped prior evidence) | `ACTION_LAYER_ONLY`; watchdog/controller caveats retained |
| M2 namespace deception/DNAT | PASS (scoped prior evidence) | No public exposure or detector coupling |
| M3 governance barrier | PASS | `DEFERRED`; RQ3 research remains NO-GO |
| M4 rootless nonadaptive closed loop | PASS | Kernel branches not requalified here |
| Repository full suite | BLOCKED | 33 governed artifact/workload failures |
| Detector effectiveness | NOT_VALIDATED | No independent held-out operational result |
| Genuine detector-triggered containment | NOT_VALIDATED | No forced anomaly or action |
| Production worker/S8 | NOT_AUTHORIZED | Worker inactive |
| B6-B2 canonical 115-feature path | NO-GO | Frozen decision unchanged |
| M5/M6 | NOT_STARTED | Explicitly out of scope |

## Safety conclusion

No host-wide firewall, route, Wi-Fi, WARP, VPN, DNS, Docker, namespace or physical-interface state was changed in this increment. The read-only host preflight used `sudo -n` only to inspect the nftables baseline. The temporary unrestricted NOPASSWD rule remains `HOST_UNRESTRICTED_NOPASSWD_REMOVAL = PENDING_OPERATOR_VERIFICATION` and must be removed by the operator during final project closeout.

This report is superseded for the latest count by
`M0_M4_END_TO_END_FINAL_ACCEPTANCE.md`: durable receipt recovery was added and
the subsequent focused/full rerun passed 87/537 tests with the same 33 governed
historical failures.
