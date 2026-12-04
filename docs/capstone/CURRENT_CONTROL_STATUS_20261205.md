# HomeNet-AiSS — Current Control Status

**Checkpoint:** 2026-12-05  
**Canonical integration:** PR [#18](https://github.com/Utkarsh56016/homenet-aiss/pull/18) and PR [#23](https://github.com/Utkarsh56016/homenet-aiss/pull/23) merged. M6 was merged by PR #23 at `905657a69059aff585d85bb278e755f738d25139`; repository documentation/control refresh PR #24 is also merged, followed by small documentation-consistency commits on `main`; fetch the live branch head before starting new work. Always fetch current branch heads before working.  
**Active implementation:** M6 dashboard is merged into `main`; no dashboard feature branch is required for normal operation. New work should start from a fresh branch based on current `main`.
**Research authority:** frozen contracts/results in `research/`, not this documentation checkpoint.  
**Repository audit:** [REPOSITORY_AUDIT_20261205.md](REPOSITORY_AUDIT_20261205.md) records the full GitHub inventory and documentation drift.

## Current milestone status

| Scope | Status | Authoritative evidence |
|---|---|---|
| M0–M5 engineering baseline | `PASS_SCOPED_WITH_L3_INCONCLUSIVE`; scoped-closed | [M1–M5 closure](M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md) |
| M5 L1 bounded ingestion | `PASS_SCOPED_INGESTION; RESOURCE_PARTIAL` | [M5 live record](m5/M5_LIVE_EXECUTION_RECORD_20261204.md) |
| M5 L2 BLOCK | `PASS_ACTION_LAYER`, isolated scope only | [M5 live action record](m5/M5_LIVE_EXECUTION_RECORD_20261205.md) |
| M5 L3 RATE_LIMIT | `INCONCLUSIVE_KERNEL_COUNTERS` | Same action record |
| M5 L4 DNAT/deception | `PASS_ACTION_LAYER_AND_DECEPTION`, isolated scope only | Same action record |
| M5 L5 controller crash recovery | `PASS_CONTROLLER_CRASH_RECOVERY`, scoped | Same action record |
| RQ1 | H1 not supported | `research/gates/rq1-gate-closure.json` |
| RQ2 | H2 supported in controlled offline evaluation | `research/gates/rq2-gate-closure.json` |
| RQ4 | Descriptive x86_64 operating envelope | `research/results/rq4/analysis/attempt_004-analysis.md` |
| RQ3 | DEFERRED / NO-GO | `research/gates/research-scope-completion-decision.json` |
| B6-B2 canonical 115-feature live equivalence | NO-GO | `research/gates/b6b2-semantic-qualification-20261204.json` |
| Operational detector effectiveness | NOT_VALIDATED | [Claim evidence index](final-report/CLAIM_EVIDENCE_INDEX.md) |
| Genuine detector-triggered containment | NOT_VALIDATED | Same index |
| Production network enforcement | NOT_AUTHORIZED | [M1–M5 closure](M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md) |
| M6 Phase 0 API/frontend audit | COMPLETE | [M6 audit](m6/M6_PRE_DESIGN_FASTAPI_FRONTEND_AUDIT.md) |
| M6 dashboard implementation | `PASS_WITH_DOCUMENTED_LIMITATIONS`; merged on `main`, rootless/read-only only | [M6 final acceptance](m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md) |

## M6 approved implementation boundary

The owner selected **Option A: lightweight explicit dual-mode console** using FastAPI with plain HTML/CSS/JavaScript. Maintain separate offline 115-feature demo and operational 18-feature runtime APIs, a read-only dashboard, accurate provenance and states, server-backed filtering/pagination, bounded time-stamped telemetry only where genuinely collected, and functional charts and logs. The owner requested the installed `unslop` Codex skill for visual design. No framework migration, production enforcement or scientific scope change was authorized.

The Phase 0 audit found two separate FastAPI apps, historical chart/telemetry
gaps and a provenance bug in offline `/v1/operational/events`. The final M6
audit records the implemented rootless repairs and their limitations below;
this status file remains an engineering control document, not a live or
scientific qualification.

## M6 final audit checkpoint (2026-12-05)

The final M6 audit branch was merged by PR #23 into `main` at
`905657a69059aff585d85bb278e755f738d25139` (feature head
`45c76682a22c83d5f00e920666109b91957118c6`). Repairs include storage-layer
event pagination, group-coherent metric retention, trusted artifact-root
handling in launcher tests, and mobile overflow correction. The rootless
M6/runtime selection passed 131 tests. The M6 full-suite records conflict:
the final acceptance reports 618 collected / 580 passed / 38 failed / 1 skipped
(which sums to 619), while this earlier control snapshot and the PR body report
579 / 38 / 1 (which sums to 618). Treat the exact count as UNRECONCILED until
the raw pytest output is checked. Historical 33-failure M0–M5 reports remain
unchanged and are not relabeled.

M6 is accepted only as a read-only rootless dashboard/runtime increment.
`LIVE_CAPTURE_QUALIFICATION=NOT_EXECUTED`, `AUTONOMOUS_ENFORCEMENT=NOT_AUTHORIZED`,
`B6-B2=NO-GO`, `RQ3=DEFERRED/NO-GO`, and operational detector effectiveness
remain `NOT_VALIDATED`. Current host sudoers contents could not be inspected
without privilege; a noninteractive sudo check was denied, so
`HOST_SUDO_CURRENT_STATE=UNVERIFIED` while the historical cleanup evidence is
preserved.

## Repository/workspace control

- `main`: authoritative integrated baseline at `c9d4a710420f15b4fbc36b08aee7c9f156713f28` (PR #24 merged after M6 PR #23).
- `feat/m6-dashboard`: historical feature branch at the merged PR head; not the current main ref.
- `wip/manuscript-wip-20261205`: separate manuscript workspace previously reported with 16 modified LaTeX files; preserve it and its external hash-verified backup. Re-check current local state before any manuscript operation.
- Older branches and eight open PRs remain for historical/gated work; inspect unique commits before disposition and do not bulk-merge/delete.
- Issue #16 remains open in GitHub despite later implementation; owner should explicitly close or update it after residual scope review.

## Testing and evidence boundaries

Previous M1–M5 focused tests: **110 passed**. Their earlier full-suite baseline: **548 passed, 33 governed frozen-artifact/workload failures**. The integration checkout with external trusted resource root recorded **562 passed, 41 failed, 1 skipped** (different environment/inputs; see [alignment record](GITHUB_ALIGNMENT_AND_PRE_M6_BASELINE_20261205.md)); do not present this as all green. M6 workspace readiness reported **80 passed** for the non-launcher API/frontend/demo subset; three additional launcher tests require a trusted artifact within the checkout. These are historical verified/reported checkpoint results, not new test execution by this documentation PR.

## Host privilege state

[M1–M5 closure](M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md) preserves historical evidence that the temporary unrestricted `/etc/sudoers.d/homenet-aiss` rule was removed and `sudo -n -k true` required a password at that cleanup checkpoint. The M6 final acceptance could not inspect current `/etc/sudoers.d` contents without privilege and records `HOST_SUDO_CURRENT_STATE=UNVERIFIED`. These statements are time-scoped, not contradictory: historical cleanup was verified, current host state was not re-inspected. Do not re-enable unrestricted sudo.

## GitHub repository hygiene

The audit observed eight open pull requests, three open issues (including completed-scope Issue #16), and 26 remote branches. No historical PR or branch was bulk-merged or deleted. The GitHub branch metadata reported `main` as unprotected with no required status checks; local tests in acceptance reports are not GitHub Actions checks. See [repository audit](REPOSITORY_AUDIT_20261205.md) for the exact inventory and recommendations.

## Authority and next gate

Research methodology and gates control publication claims. Current runtime contracts and tests control engineering descriptions. Scoped isolated action-layer PASS must not be called autonomous operational containment. M6 is merged and accepted only as a rootless/read-only engineering release. Preserve negative findings, unknowns and raw evidence. The current host sudoers state remains UNVERIFIED in the M6 acceptance; do not infer present host privilege state from historical cleanup evidence. Historical dated project files may contain earlier `IN PROGRESS` / `NOT STARTED` statements; interpret them as archived checkpoints, not the current authority.
