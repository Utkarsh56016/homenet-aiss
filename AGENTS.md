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

## Active capstone autonomy workflow (2026-12-03)

**Read before every new capstone/Codex task:** [program index](docs/autonomy/README.md), [A–G roadmap](docs/autonomy/ROADMAP.md), [implementation workflow](docs/autonomy/WORKFLOW.md), [gate ledger](docs/autonomy/DECISIONS_AND_GATES.md), `.planning/STATE.md`, and relevant latest scoped runbook/inspection result.

**Current verified engineering boundary:** Milestone A **BOUNDED REAL LAB ACCEPTED** on reviewed branch `feat/autonomous-monitoring-a` at `8aa25e9e1983127581f88f1cc2ab8526122745d1`, based on the operator's 20-minute run, 23 finalized sessions, 12 real owned ICMP observations, zero reported failures, restart evidence and SHA-256 verification of 69 operator-local files. B0 feasibility/data contract is **documentation-complete** on `docs/milestone-b0-live-detector` (`607d821f`). Independent review supports **rootless feature-only B1 implementation** under [the scoped handoff](docs/autonomy/B0_REVIEW_AND_B1_HANDOFF.md); B1 itself is unimplemented and no training/scoring/privileged capture or action permission is implied.

**Never imply** that completed monitoring means canonical live 115-feature IF/AE inference, a trained/validated new live detector, 24/7 availability, zero kernel packet loss or automatic containment. V1/V2 remain non-actuating shadow experiments; RQ3 is deferred. Production S8 worker inactive and `NOT_AUTHORIZED`; independent disposable R3-2C qualification is not production actuation.

**Task selection:** For this research program the owner explicitly elected GSD Discuss -> Plan -> Execute -> Verify -> Ship for substantial Codex engineering increments. Preserve the installer-managed GSD configuration above; use the project workflow documents for scientific/safety constraints, and reconcile any contradictory automated-task guidance rather than silently deleting managed instructions.

**Parallel editing:** B0 documentation has been pushed on `docs/milestone-b0-live-detector` (draft PR #9); autonomy program alignment is on a separate docs branch (draft PR #8). Review/merge B0 first and then reconcile the alignment PR. B1 Codex should use a separate new worktree/branch with the reviewed B0 commit as an ancestor. Do not overwrite protected manuscript files (16 historically dirty paths), or merge/rebase/reset without reviewing Git status and PR diffs.

**Operator discipline:** R0 read-only first; R1 benign offline; R2 isolated owned-lab bounded and specifically reviewed; R3 requires a separate research/actuation gate. Operator runs and reports actual evidence; no root commands from a source-code review or model output. Preserve every failed run, immutable S9/Milestone A evidence and original frozen experiment contracts. An engineering PR does not grant research or enforcement authorization.
