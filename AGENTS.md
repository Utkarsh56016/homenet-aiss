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
