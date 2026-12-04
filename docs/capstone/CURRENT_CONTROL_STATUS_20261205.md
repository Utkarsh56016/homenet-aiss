# HomeNet-AiSS — Current Control Status

**Checkpoint:** 2026-12-05  
**Canonical integration:** PR [#18](https://github.com/Utkarsh56016/homenet-aiss/pull/18) merged; `main` at `a48c0d14dc0f039fa5f0df595762d0c88ccd0457` at the verified checkpoint. Always fetch current branch heads before working.  
**Active implementation:** `feat/m6-dashboard`; owner-approved dual-mode dashboard/runtime is rootless engineering accepted with documented limitations in the final M6 audit.
**Research authority:** frozen contracts/results in `research/`, not this documentation checkpoint.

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
| M6 dashboard implementation | `PASS_WITH_DOCUMENTED_LIMITATIONS`; rootless only | [M6 final acceptance](m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md) |

## M6 approved implementation boundary

The owner selected **Option A: lightweight explicit dual-mode console** using FastAPI with plain HTML/CSS/JavaScript. Maintain separate offline 115-feature demo and operational 18-feature runtime APIs, a read-only dashboard, accurate provenance and states, server-backed filtering/pagination, bounded time-stamped telemetry only where genuinely collected, and functional charts and logs. The owner requested the installed `unslop` Codex skill for visual design. No framework migration, production enforcement or scientific scope change was authorized.

The Phase 0 audit found two separate FastAPI apps, historical chart/telemetry
gaps and a provenance bug in offline `/v1/operational/events`. The final M6
audit records the implemented rootless repairs and their limitations below;
this status file remains an engineering control document, not a live or
scientific qualification.

## M6 final audit checkpoint (2026-12-05)

The active branch merged current `origin/main` normally at
`e736205c5634cfbae638c09e4c1e0179403e0f83`. The final audit repaired
storage-layer event pagination, group-coherent metric retention, trusted
artifact-root handling in launcher tests, and a mobile document-overflow edge.
The rootless M6/runtime selection passed 131 tests; the full checkout result is
579 passed, 38 governed artifact/workload failures and 1 skipped after
restoring legacy shadow contract markers. Historical 33-failure M0–M5 reports
remain unchanged and are not relabeled.

M6 is accepted only as a read-only rootless dashboard/runtime increment.
`LIVE_CAPTURE_QUALIFICATION=NOT_EXECUTED`, `AUTONOMOUS_ENFORCEMENT=NOT_AUTHORIZED`,
`B6-B2=NO-GO`, `RQ3=DEFERRED/NO-GO`, and operational detector effectiveness
remain `NOT_VALIDATED`. Current host sudoers contents could not be inspected
without privilege; a noninteractive sudo check was denied, so
`HOST_SUDO_CURRENT_STATE=UNVERIFIED` while the historical cleanup evidence is
preserved.

## Repository/workspace control

- `main`: authoritative integrated baseline from PR #18.
- `feat/m6-dashboard`: active dashboard development, separate clean worktree at `/home/mishaz/Documents/homenet-aiss-m6` as reported by the owner.
- `wip/manuscript-wip-20261205`: owner's separate working manuscript checkout; 16 uncommitted LaTeX files preserved.
- Manuscript backup at `/home/mishaz/HN-AISS-MANUSCRIPT-WIP-BACKUP-20261205-022540`, reported 16/16 SHA-256 checks passed; do not modify or commit these files from the docs/dashboard workflows.
- Older branches/draft PRs are historical evidence unless a specific unique change is audited; do not bulk-merge or delete them.
- This control-docs branch is independent from Codex's feature branch. Merge it only after checking that the active M6 branch has not modified the same files.

## Testing and evidence boundaries

Previous M1–M5 focused tests: **110 passed**. Their earlier full-suite baseline: **548 passed, 33 governed frozen-artifact/workload failures**. The integration checkout with external trusted resource root recorded **562 passed, 41 failed, 1 skipped** (different environment/inputs; see [alignment record](GITHUB_ALIGNMENT_AND_PRE_M6_BASELINE_20261205.md)); do not present this as all green. M6 workspace readiness reported **80 passed** for the non-launcher API/frontend/demo subset; three additional launcher tests require a trusted artifact within the checkout. These are historical verified/reported checkpoint results, not new test execution by this documentation PR.

## Host privilege cleanup

[M1–M5 closure](M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md) documents that the temporary unrestricted `/etc/sudoers.d/homenet-aiss` rule was removed after privileged tests and `sudo -n -k true` required a password. Its detailed local evidence is outside Git under `/home/mishaz/HN-AISS-M5-SUDO-CLEANUP-20261205/`. This resolves the *then-pending* cleanup checkpoint; it is not proof of the host's privilege state at every future date. Do not re-enable unrestricted sudo.

## Authority and next gate

Research methodology and gates control publication claims. Current runtime contracts and tests control engineering descriptions. Scoped isolated action-layer PASS must not be called autonomous operational containment. M6 may ship only after genuine UI/browser/API/test evidence and owner engineering acceptance. Preserve negative findings, unknowns and raw evidence. Historical dated project files may contain earlier `IN PROGRESS` / `NOT STARTED` statements; interpret them as archived checkpoints, not the current authority.
