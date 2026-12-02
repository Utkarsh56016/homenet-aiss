# Autonomous-defence implementation and evidence workflow

**Status:** active engineering overlay; the controlling research roadmap, locked research contracts and operator-specific safety gates take precedence on methodology and privilege.

## 1. Responsibility and source precedence

- **Proposal PDF:** original academic intent/roles; **PRD:** initial product objectives/metrics; **architecture_fixed.md:** historical target and conceptual modules, **not** evidence that Redis, Jetson, Cowrie, VLAN quarantine or end-to-end actuation are implemented.
- **HomeNet_AiSS_Research_Roadmap_Context.md:** controlling science; **research/contracts, research/gates, research/findings:** versioned frozen scientific evidence and specific gate status.
- **Latest checked-in code/config + immutable operator evidence:** actual deployed behavior for the exact tested commit.
- **This active roadmap and operator runbooks:** approved future engineering order. Historical `.planning/ROADMAP.md` phases and `.planning/STATE.md` frontmatter remain retained; current autonomy status belongs in `DECISIONS_AND_GATES.md` until reconciled.
- **Paper writing workflow:** scientific claims must trace gap -> RQ -> hypothesis -> implementation -> experiment -> raw evidence -> statistics -> finding -> claim; literature claims must cite verified primary sources.

If sources conflict, record both positions with a disposition. A new product target must not rewrite science, a safety approval or an experiment outcome.

## 2. GSD implementation cycle

**Discuss -> Plan -> Execute -> Verify -> Ship.** Every scoped Codex task identifies:
1. Objective and why this increment matters to the research.
2. Baseline branch/commit, owner, affected files/interfaces, threat/safety boundaries and explicit non-goals.
3. Facts/Evidence/Hypotheses/Assumptions/Unknowns and decisions requiring review.
4. Acceptance criteria, negative/regression/failure tests and measured limits.
5. Expected artifacts: code, tests, configs, runbook, evidence IDs/hashes and changed-source summary.
6. What must not change: frozen science/results/models/thresholds, failed runs, source labels, accepted evidence, manuscript changes, host networking.

Ship only verified engineering scope; it **never** implies a research gate, production permission or manuscript contribution. Inspect existing source and architecture first; prefer additive, small, revertible changes.

## 3. Parallel work / Git branching

- Canonical shared repo: `Utkarsh56016/homenet-aiss`. Never assume local worktree HEAD == GitHub default branch. Pin every review to an exact commit.
- **Active Codex B0 work** owns its B0 feasibility/protocol outputs and GSD state updates. The autonomy-program documentation effort uses `docs/autonomous-defense-program-20261203` based on the accepted Milestone A commit and does not write Codex's worktree.
- Separate branches **and separate worktrees** for code, docs, actuator and paper edits. Avoid overlapping paths; specifically do not concurrently edit `.planning/STATE.md`, live-model contracts or B0 outputs.
- Commit/push only scoped changes, run documented validation, report branch + SHA + tests + clean/dirty state. PR reviews must compare base and head; keep documentation PR **draft** until Codex B0 is reconciled, and only merge intentionally. Do not force-push/reset/stash/clean away protected manuscript paths.
- Prior S8 drafts and independently accepted R3-2C disposable kernel code are **not** silently merged into live monitoring. Review threat model/worker integration separately.
- Use protected, backward-compatible API/source-label changes. Keep `OFFLINE_DEMO` and `SIMULATED_OFFLINE` distinct from `LIVE_PACKET_OBSERVATION`, `SHADOW_NO_ACTION` and `NETWORK_ENFORCEMENT`.

## 4. Operator gate execution

**R0:** read-only facts first. **R1:** local/offline benign execution. **R2:** exact owned-lab topology/capture only after preflight and bounded operator scope. **R3:** independent scientific or actuation decision with named rule, tolerance, rollback and evidence.

Before each experiment: check HEAD, clean/dirt state, approved namespace inode/boot/interface indices, host route/WARP/network baseline where relevant, watchdog/worker mode, disk/memory capacity and immutable evidence root. Explain expected results, failure meanings, side effects and rollback *before* running a privileged block. Operator executes and pastes complete output. On divergence, preserve the attempt and stop; no blind rerun or retroactive gate PASS.

For new scientific runs use `HN-AISS-<PHASE>-<YYYYMMDD>-<NNN>`, Git SHA, config, input/dataset/hash, seed, environment/hardware, raw outputs and separate derived analysis. Validation/demo runs must also have unique directories, event IDs and preserved failed attempts. Seal finalized directories with a SHA-256 manifest only after all writers exit; verify the manifest and keep an independent backup. A hash is evidence of consistency/identity, not experiment validity or source trustworthiness.

## 5. Live evidence data-plane contract

```text
approved namespace capture
  -> packet provenance + event time + session/rotation identifier
  -> B1 validated new schema/window (future)
  -> B2 approved candidate model (future)
  -> B3 shadow score/event lineage (future)
  -> C shadow policy proposal (future)
  -> D independently authorized exact-scope worker (future)
```

No direct connection of B5 capture to frozen N-BaIoT models. Unknown devices are not assumed to be Danmini or another trained device. Model agreement is not calibrated confidence; unverified vendor vulnerability heuristics are not device-specific CVE/CVSS facts. A session-log gap is not proof of zero capture loss.

A service intended for 24/7 operation needs retention/archival strategy, bounded crash budget, persistent health/error metrics, rotation-gap accounting, pressure/backpressure, and a separate measured availability/load acceptance campaign. Milestone A's 20-minute low-traffic run does not satisfy 24/7 criteria.

## 6. Gate checklist for every PR

- [ ] Source and runbook/contract baseline pinned
- [ ] Scope, dependency, research impact and permission tier stated
- [ ] No frozen artifacts or historical experiment outputs altered
- [ ] Regression and boundary/failure tests passed; exact commands/results retained
- [ ] Provenance and unknown/fail-closed behavior verified
- [ ] Observed result separated from proposed/expected result
- [ ] Documentation and state claims reconciled with evidence
- [ ] Negative findings preserved
- [ ] Commit pushed and working tree status reported
- [ ] Independent human review completed before any change to live actuation or research gates
