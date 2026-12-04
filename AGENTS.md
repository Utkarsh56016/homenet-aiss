<!-- GSD Configuration — managed by gsd-core installer -->
# Instructions for GSD

- Use the gsd-core skill when the user asks for GSD or uses a `gsd-*` command.
- Treat `/gsd-...` or `gsd-...` as command invocations and load the matching file from `.github/skills/gsd-*`.
- When a command says to spawn a subagent, prefer a matching custom agent from `.github/agents`.
- Do not apply GSD workflows unless the user explicitly asks for them.
- After completing any `gsd-*` command (or any deliverable it triggers: feature, bug fix, tests, docs, etc.), ALWAYS: (1) offer the user the next step by prompting via `ask_user`; repeat this feedback loop until the user explicitly indicates they are done.
<!-- /GSD Configuration -->

## Current checkpoint (supersedes historical status statements below)

**2026-12-05:** See [Current Control Status](docs/capstone/CURRENT_CONTROL_STATUS_20261205.md). PR #18 merged; M0–M5 scoped closed with L3 inconclusive; M6 audit complete, owner-approved dual-mode dashboard implementation in progress on `feat/m6-dashboard`, not accepted. The manuscript WIP is preserved separately on `wip/manuscript-wip-20261205`; never modify its 16 dirty LaTeX files from M6. The temporary unrestricted passwordless sudo rule was **reported removed and verified** in [M1–M5 closure](docs/capstone/M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md); do not reinstate it. The old M0-in-progress and pending sudo reminder sections below are archived chronology, not the current gate. Scientific and privileged-action gates remain independently binding.

## Persistent Repository Sync Rule

GitHub remote `origin` is the canonical shared repository for HomeNet-AiSS.

After every verified GSD increment or completed scoped deliverable:

1. Run the required verification/tests for that increment.
2. Check `git status` and review the scoped diff.
3. Commit only the intended project changes with a meaningful commit message.
4. Push the current branch to `origin`.
5. Report:
   - branch name
   - commit SHA
   - verification/tests run
   - whether the working tree is clean after the push

Do not:

- Force-push shared or research branches.
- Commit secrets, credentials, tokens, or private keys.
- Commit large raw datasets, PCAP corpora, generated model binaries, or other intentionally gitignored artifacts.
- Overwrite or delete failed experiment evidence.
- Silently change research methodology while implementing software.

For publication-grade experiments, preserve traceability to:

Experiment ID + Git commit + config + dataset/version/hash + seed + environment + raw outputs.

GSD "Ship" means the engineering increment passed acceptance criteria. It does not mean a research gate passed, a hypothesis was supported, or a paper claim was validated.

If the repository state and research methodology documents diverge, stop and surface the conflict before proceeding.

## Active hands-on laptop validation workflow (2026-12-01)

The active capstone execution direction is **laptop-only, operator-run, step-by-step gated inspection**. The dry-run offline engineering core is accepted; real live capture and B6-B2 ML integration are separate gates. The physical Jetson Nano is excluded from active acceptance because the project owner reports faulty hardware.

**Before any capstone inspection, Codex task or Linux networking step, read**:
1. `.planning/STATE.md`
2. `docs/capstone/LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md`
3. `docs/capstone/HANDS_ON_VALIDATION_PROTOCOL.md`
4. The most recent `docs/capstone/inspection/` evidence log

For laptop testing: reviewing assistant issues a **small explained R0 read-only command block** -> operator runs it -> pastes real output -> reviewer separates Facts/Evidence/Hypotheses/Unknowns, decides PASS/PARTIAL/FAIL/BLOCKED -> only then advance. Explain why/healthy/failure/rollback for commands. Never assume the repository is a live terminal, or advance gates from Codex's self-report alone. No privileged network changes, live adapter, synthetic OOD inference, or real enforcement without their separate specific authorizations. Preserve 16 uncommitted manuscript changes and frozen research evidence. Do not commit personal IP/MAC data.

**Current hands-on gate:** `LAPTOP_S1_PREFLIGHT_ACCEPTED` (2026-12-01); **S2 isolated-lab DESIGN ONLY**, no privileged construction approved. See `docs/capstone/STATUS_REPORT_2026-12-01.md`, `docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md` and `docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md` before issuing another command.

## HomeNet-AiSS Active Control (2026-12-04)

**Before any HomeNet-AiSS development, read [docs/capstone/CONTROL_REPO_INDEX.md](docs/capstone/CONTROL_REPO_INDEX.md) and [docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md](docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md).** These contain the current laptop-only M0–M6 implementation direction, while approved research gates control scientific methodology. Do not take older August GSD/B-phase, Jetson or Phase-0 wording as active delivery status.

**Current:** M0 evidence/observability cleanup **IN PROGRESS**, pending Codex's final report. **Next Codex batching:** M1+M2 (autonomous defence + isolated deception), M3+M4 (research-gated adaptation + closed loop), M5+M6 (research evaluation + dashboard/laptop IoT demo). Each milestone has an independent gate. In every batch: Inspect → Discuss → Plan → Execute → Unit/contract tests → Integration tests → separately approved isolated live qualification → Verify → evidence freeze → Ship. Existing GSD workflow still applies when invoked; do not silently claim any research hypothesis passed.

Key nonnegotiables: preserved RQ1/RQ2/RQ4 outcomes and B6-B2 NO-GO; RQ3 adaptation remains deferred until a separately approved research protocol; operational model effectiveness and detector-triggered containment remain NOT_VALIDATED. Fail closed, no uncontrolled network mutation, and do not treat broad task instructions as Stage-B action-specific approval. Default network enforcement stays NOT_AUTHORIZED. No Jetson/JetPack/ARM64 deployment. Do not overwrite dirty manuscript or immutable experiment evidence.

## Temporary host sudo privilege — final-removal reminder

The operator reported enabling unrestricted `NOPASSWD: ALL` for local Linux user `mishaz` temporarily during HomeNet-AiSS qualification. Treat this as **unverified host state**, not a permanent desired configuration or experiment authorization. Continue to enforce exact action-scoped privileged safety gates.

**MANDATORY at final M6/project completion and final GSD Ship:** explicitly remind the operator to remove the temporary unrestricted NOPASSWD rule, validate with `visudo -c`, invalidate cached sudo credentials (`sudo -k`), and confirm unrestricted passwordless root access is disabled. Prefer removal immediately after the last privileged experiment. Do not alter unrelated sudo policies or commit credentials/full sudoers contents. Keep `HOST_UNRESTRICTED_NOPASSWD_REMOVAL=PENDING_OPERATOR_VERIFICATION` until verified on the operator's machine. See `docs/capstone/CONTROL_REPO_INDEX.md`.

