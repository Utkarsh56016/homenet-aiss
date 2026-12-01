<!-- GSD Configuration — managed by gsd-core installer -->
# Instructions for GSD

- Use the gsd-core skill when the user asks for GSD or uses a `gsd-*` command.
- Treat `/gsd-...` or `gsd-...` as command invocations and load the matching file from `.github/skills/gsd-*`.
- When a command says to spawn a subagent, prefer a matching custom agent from `.github/agents`.
- Do not apply GSD workflows unless the user explicitly asks for them.
- After completing any `gsd-*` command (or any deliverable it triggers: feature, bug fix, tests, docs, etc.), ALWAYS: (1) offer the user the next step by prompting via `ask_user`; repeat this feedback loop until the user explicitly indicates they are done.
<!-- /GSD Configuration -->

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
