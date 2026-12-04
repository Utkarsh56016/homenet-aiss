# HomeNet-AiSS — Control Repository Index and Operating Contract

> **Current checkpoint, 2026-12-05:** [Current Control Status](CURRENT_CONTROL_STATUS_20261205.md) supersedes this document's earlier M0-in-progress, M5 pending, feature-branch and sudo-cleanup-pending statements. PR #18 has merged into `main`; M0–M5 is scoped-closed with L3 inconclusive and M6 implementation is underway separately, not accepted. The temporary unrestricted sudo rule was removed according to [M1–M5 closure](M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md). The detailed 2026-12-04 state below remains historical context.

**Effective:** 2026-12-04  
**Active delivery:** Linux x86_64 laptop only; original autonomous defence + deception + governed adaptation vision remains in scope  
**Current development gate:** **M3 engineering barrier and M4 rootless nonadaptive integration delivered; RQ3 adaptation and privileged detector-triggered containment remain gated.** M0 closeout remains an engineering result with the documented 33 frozen-input failures and local-only verification of ignored raw evidence.
**Source branch:** `feat/issue16-operational-complete`; always verify live HEAD before new work.

## What to read first (in order)

| Authority | File | What it controls |
|---|---|---|
| 1. Scientific | Project research roadmap and approved `research/gates/` research contracts | RQs, hypotheses, datasets, thresholds, experimental validity, publication claims, RQ3 deferral. Frozen findings cannot be changed by engineering convenience |
| 2. Active engineering | [HOMENET_AISS_REMAINING_VISION_ROADMAP.md](HOMENET_AISS_REMAINING_VISION_ROADMAP.md) | M0–M6 deliverables, exit gates, sequence, scope and authorized Codex shots |
| 3. Current control state | [`.planning/STATE.md`](../../.planning/STATE.md) | Historical state plus newest active continuation section. Older August YAML/status fields are **historical legacy fields**, not a license to restart B6-B2 |
| 4. Research / historical planning | [`.planning/ROADMAP.md`](../../.planning/ROADMAP.md), [`.planning/REQUIREMENTS.md`](../../.planning/REQUIREMENTS.md), [`.planning/CAPSTONE_COMPLETION_PLAN.md`](../../.planning/CAPSTONE_COMPLETION_PLAN.md) | Earlier research / B-phase planning; read for provenance, not as current implementation task list |
| 5. Evidence and release boundaries | [final-report/ACCEPTANCE_MATRIX.md](final-report/ACCEPTANCE_MATRIX.md), [final-report/LIMITATIONS.md](final-report/LIMITATIONS.md), [final-report/FULL_SUITE_RESULTS.md](final-report/FULL_SUITE_RESULTS.md) | Actual tested versus unsupported capabilities, regressions and scientific limitations |
| 6. Operator safety | [ISSUE16_STAGE_B_RUNBOOK.md](ISSUE16_STAGE_B_RUNBOOK.md), [FINAL_LAPTOP_OPERATIONAL_ACCEPTANCE.md](FINAL_LAPTOP_OPERATIONAL_ACCEPTANCE.md), `research/gates/s8-stage-b-action-approval-template.json` | Explicit namespace-only approvals, TTL, rollback, traffic-effect and host-state evidence |
| 7. Report handoff | [final-report/TEAMMATE_FINAL_REPORT_HANDOFF.md](final-report/TEAMMATE_FINAL_REPORT_HANDOFF.md) | Report inputs, benchmark plots, missing evidence and wording constraints |
| 8. S8 bridge | [S8_WORKER_BRIDGE_CONTRACT.md](S8_WORKER_BRIDGE_CONTRACT.md), [S8_BRIDGE_LIVE_AUTHORIZATION_TEMPLATE.md](S8_BRIDGE_LIVE_AUTHORIZATION_TEMPLATE.md) | Authenticated opt-in bridge contract and required per-run approval record |

**Control audit:** [CONTROL_AUDIT_20261204.md](CONTROL_AUDIT_20261204.md) records reviewed surfaces, conflicts and corrections. It is a documentation audit, not a new test run.

## Current verified engineering boundary (not a completion declaration)

- Bounded live source observed and scoped isolated-lab nftables BLOCK and tc RATE_LIMIT were individually qualified. The independent BLOCK controller-death containment interval remains **INCONCLUSIVE**.
- A separately versioned 18-feature Isolation Forest runtime, policy *proposals*, supervised operator lifecycle, model artifact integrity checks, SQLite and versioned read-only API/metrics exist and have rootless test evidence.
- The normal operational service remains **SIMULATED_OFFLINE / NOT_AUTHORIZED** for kernel execution; this is deliberate. No genuine detector-triggered containment/effectiveness evaluation is accepted.
- M1 now has a fail-closed evaluation workflow and rootless proposal correlation, but effectiveness and autonomous containment remain `NOT_VALIDATED`.
- M2 now has a loopback-only replaceable deception provider, hashed interaction evidence and dry-run REDIRECT contracts; namespace isolation and real REDIRECT remain `BLOCKED`/`NOT_AUTHORIZED`.
- M3 now has a disabled-by-default provenance/candidate/promotion/rollback barrier; RQ3 remains `DEFERRED` and no trusted model is updated.
- M4 now has a rootless nonadaptive closed-loop ledger and read-only lifecycle/adaptation status surfaces; privileged detector-triggered containment remains `NOT_VALIDATED`.
- Historical canonical 115-feature B6-B2 remains **NO-GO**; separate 18-feature operational baseline is **not** N-BaIoT-equivalent.
- Latest rootless evidence: 175 scoped operational/action tests pass; final compatible full suite is 486 PASS / 33 frozen-artifact failures; synthetic telemetry benchmark 15,860.14 vs 15,663.14 packets/s for the matched configuration.
- Final M0–M4 backend acceptance (2026-12-04) adds a bounded/idempotent
  operational-runtime shutdown/idempotency repairs and 87-test focused integration gate.
  The exact committed-tree suite collected 570 tests: 537 passed and 33
  governed frozen-artifact/workload tests remained unavailable. See
  `M0_M4_FINAL_BACKEND_INTEGRATION_ACCEPTANCE.md`; this does not change the
  scoped live/action or scientific gates above.
- The final live-loop review confirms the operational-to-S8 worker bridge is
  implemented and rootless-verified but remains opt-in and disabled; genuine
  detector-triggered kernel execution remains `BLOCKED` pending fresh
  action-specific authorization and live kernel evidence. See
  `S8_WORKER_BRIDGE_CONTRACT.md`.

## Approved implementation batches

**M0 closeout → Shot 1 [M1 + M2] → Shot 2 [M3 + M4] → final Shot [M5 + M6].**

Each paired shot may share one Codex master prompt **but each individual milestone has its own PASS / FAIL / INCONCLUSIVE / BLOCKED / NOT_VALIDATED gate**. No milestone may borrow another's evidence to claim autonomous protection, deception effectiveness, adaptation success or performance.

Internal execution: **Inspect → GSD Discuss → Plan → Execute → unit/contract tests → integration tests → separately approved isolated live qualification → Verify → raw evidence freeze → Ship**.

M1 detector must use an independently sealed benign/held-out evaluation and frozen validation-only thresholds. M2 should use isolated replaceable deception components, preserve sessions and verify isolation before any REDIRECT. M3 cannot claim or run adaptation hypothesis testing without approved RQ3 protocol/held-out/leakage and benign-safety gate; M4 can test nonadaptive accepted paths while M3 remains blocked. M5 needs traceable measured results, not fabricated plots. M6 laptop + M5StickC Plus2/hotspot topology must demonstrate actual capture/control placement; do not assume traffic visibility. No Jetson/JetPack/ARM64 deployment required.

## Next-session / Codex startup checklist

1. Read this index, active roadmap and newest STATE continuation, then verify branch, SHA, `git status`, local dirty manuscripts and open/pending Codex changes. **Never force-reset or overwrite ongoing milestone work.**
2. Verify the M0 report, hashes and durability of raw evidence (especially files previously under `/tmp`) before relying on it for later milestones.
3. Confirm accepted research gates and RQ3 status, then inspect implementation and design a scoped M1+M2 batch without silently enabling production firewall or claiming model accuracy.
4. Every new privileged action needs **fresh, action-specific operator authorization** and exact namespace/interface/command/TTL/watchdog/rollback/host baseline. Rootless tests are not kernel action qualification.
5. Record each experiment's ID + commit + config + dataset/workload/hash + seed + environment + raw outputs; preserve failures, publish figures from measured data only.
6. Before shipping: update active roadmap M-status, STATE current-section, acceptance/limitations and claim-evidence ledger; commit and push scoped changes; report actual test failures and blocked approvals.
7. When documentation conflicts, distinguish **historical** from **current** and **engineering scope** from **scientific authority**. Stop on unresolved scientific contradiction.

## Explicit exclusions and claim discipline

No Jetson deployment; no uncontrolled host LAN/Internet mutation; no ARP spoofing as preferred scientific capture; no fake alert results; no calling DROP VLAN isolation; no claiming IF/AE agreement calibrated confidence; no treating vendor-risk guesses as exact CVE/CVSS; no mixing malicious honeypot data into trusted-benign normality training. Prior RQ1 H1 NOT_SUPPORTED, RQ2 H2 SUPPORTED and RQ4 frozen results remain unchanged. RQ3 remains deferred.

**This index summarizes current control decisions; it is not an operator authorization, a grant of research approval, or a claim that the full vision has passed.**

## Temporary passwordless sudo — mandatory final closeout

**OPEN SECURITY CLEANUP REQUIREMENT (2026-12-04):** The operator reports enabling `NOPASSWD: ALL` for Linux account `mishaz` temporarily to unblock HomeNet-AiSS privileged lab testing. This is a user-reported host configuration, **not verified by this repository review**, not a security recommendation, and **not authorization to bypass experiment-specific safety/identity/watchdog/rollback gates**.

**Mandatory reminder at HomeNet-AiSS project completion (M6/final delivery), and preferably immediately after privileged lab testing:** remind the operator to revoke unrestricted passwordless sudo. Codex/final handoff must make this a visible, unresolved security checklist item until **operator-supplied host evidence** verifies removal.

**Required closeout:** identify the exact active rule and its origin via a privileged, reviewed sudoers inspection; remove/comment **only the temporary unrestricted rule**, leaving unrelated sudo policies unchanged; validate sudoers syntax with `visudo -c`; verify `sudo -k` then `sudo -n true` is denied (or otherwise proves unrestricted passwordless root is no longer available); record the sanitized verification result and timestamp. Do not copy sudoers contents, secrets, passwords, or sensitive host configuration into the public repo. If another independently permitted NOPASSWD rule makes `sudo -n true` succeed, document the specific rule/verification limitation rather than falsely marking cleanup passed.

**Gate:** `HOST_UNRESTRICTED_NOPASSWD_REMOVAL` = `PENDING_OPERATOR_VERIFICATION`. Final project-security closeout cannot be marked PASS until this is resolved. This is distinct from, and must not alter, scientific experiment acceptance or historical results.

