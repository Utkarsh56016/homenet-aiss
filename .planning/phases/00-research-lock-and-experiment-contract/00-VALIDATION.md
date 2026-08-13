---
phase: 00
slug: research-lock-and-experiment-contract
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-08-14
---

# Phase 00 - Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | None detected in this checkout |
| **Config file** | none - Wave 0 must introduce targeted validation tooling if plans need it |
| **Quick run command** | `node .codex/gsd-core/bin/gsd-tools.cjs query init.phase-op 0` |
| **Full suite command** | targeted Phase 0 schema/document validators introduced by the plan, then `git diff --check` |
| **Estimated runtime** | to be set after Wave 0 validator implementation |

---

## Sampling Rate

- **After every task commit:** Run the targeted validator for the changed Phase 0 artifact plus `git diff --check`.
- **After every plan wave:** Run all Phase 0 validators and `node .codex/gsd-core/bin/gsd-tools.cjs query init.phase-op 0`.
- **Before `$gsd-verify-work`:** All Phase 0 validators must pass and human gate decisions must be recorded where required.
- **Max feedback latency:** to be established once the Wave 0 validation command exists.

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 00-W0-01 | TBD | 0 | RP-01-RP-04 | methodology-drift | Literature dossier/matrix has required fields and no frozen claim lacks evidence links | schema + document lint | planner-defined validator against fixtures | no - Wave 0 | pending |
| 00-W0-02 | TBD | 0 | EC-01-EC-09 | leakage | Contract records contain dataset, mapping, split, leakage, feature, model, threshold, and policy fields | schema validation | planner-defined validator against fixtures | no - Wave 0 | pending |
| 00-W0-03 | TBD | 0 | EM-01-EM-06 | invalid-inference | Evaluation protocol declares metrics, aggregation units, statistical assumptions, intervals/effects, failed-run handling, and ablations | schema + document lint | planner-defined validator against fixtures | no - Wave 0 | pending |
| 00-W0-04 | TBD | 0 | SV-01-SV-07 | safety-overclaim | Threat model, topology, terminology, and adaptation boundaries are explicit | schema + prohibited-term lint | planner-defined validator against fixtures | no - Wave 0 | pending |
| 00-W0-05 | TBD | 0 | MF-05 | status-overclaim | Engineering ship, research-gate disposition, and hypothesis outcome remain distinct | document lint | planner-defined validator against fixture status record | no - Wave 0 | pending |

---

## Wave 0 Requirements

- [ ] Minimal schema/document validation command and fixture set covering RP-01-RP-04, EC-01-EC-09, EM-01-EM-06, SV-01-SV-07, and MF-05.
- [ ] Canonical status and gate vocabulary so implementation cannot infer research readiness from engineering acceptance.
- [ ] Prohibited-overclaim terminology lint that detects at least unsupported `calibrated confidence`, `VLAN isolation` for firewall DROP/BLOCK, and unsupported exact CVE/CVSS attribution from OUI/manufacturer heuristics in Phase 0 artifacts.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Literature freeze approval | RP-01-RP-04 | Determining novelty threats and sufficiency of literature evidence requires reviewer judgment | Review the literature matrix, nearest-work dossier, contradiction register, and freeze decision record before marking any RQ/gap/contribution frozen |
| Experiment contract freeze approval | EC-01-EC-09, EM-01-EM-06 | Dataset, split, feature, model, threshold, policy, metric, and statistical decisions are scientific methodology choices | Confirm every unresolved item either has a recorded freeze decision or an explicit downstream research-ready blocker |
| Safety and RQ3 disposition approval | SV-01-SV-07 | Testbed safety and adaptation survival/deferment cannot be inferred from schema validity alone | Review threat model, permitted topology/actions, confirmed-malicious criteria, leakage protections, and RQ3 survival/deferment rationale |

---

## Validation Sign-Off

- [ ] All tasks have automated verify commands or Wave 0 dependencies.
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify or explicit manual gate.
- [ ] Wave 0 covers all missing validator and fixture references.
- [ ] No watch-mode flags.
- [ ] Feedback latency target recorded after Wave 0.
- [ ] `nyquist_compliant: true` set in frontmatter only after validation coverage is implemented and reviewed.

**Approval:** pending
