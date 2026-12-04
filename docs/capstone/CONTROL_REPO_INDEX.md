# HomeNet-AiSS — Control Repository Index and Operating Contract

**Effective:** 2026-12-04  
**Active delivery:** Linux x86_64 laptop only; original autonomous defence + deception + governed adaptation vision remains in scope  
**Current development gate:** **M0 ENGINEERING_CLOSEOUT_ACCEPTED_WITH_LIMITATIONS** following evidence cleanup commit `e1ed1818603ab01fc36849750542eb4168e7e44a`. **Next: M1+M2 combined scoped Codex shot.** The historical full suite still has 33 frozen-input failures; ignored raw archive checksums were reported locally and are not independently hash-verified from GitHub.  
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

**Control audit:** [CONTROL_AUDIT_20261204.md](CONTROL_AUDIT_20261204.md) records reviewed surfaces, conflicts, corrections and remaining M0 evidence gates. It is a documentation audit, not a new test run.

## Current verified engineering boundary (not a completion declaration)

- Bounded live source observed and scoped isolated-lab nftables BLOCK and tc RATE_LIMIT were individually qualified. The independent BLOCK controller-death containment interval remains **INCONCLUSIVE**.
- A separately versioned 18-feature Isolation Forest runtime, policy *proposals*, supervised operator lifecycle, model artifact integrity checks, SQLite and versioned read-only API/metrics exist and have rootless test evidence.
- The normal operational service remains **SIMULATED_OFFLINE / NOT_AUTHORIZED** for kernel execution; this is deliberate. No genuine detector-triggered containment/effectiveness evaluation is accepted.
- **Deception/honeypot, REDIRECT, attack-evidence correlation and adaptation are not integrated or scientifically qualified** as the original vision requires.
- Historical canonical 115-feature B6-B2 remains **NO-GO**; separate 18-feature operational baseline is **not** N-BaIoT-equivalent.
- Latest referenced observations prior to ongoing M0 cleanup: 172 scoped rootless PASS; isolated Torch full suite 475 PASS / 41 FAIL (36 research-artifact/integrity inputs and five historical scikit-learn profile mismatches); synthetic telemetry benchmark 15,860.14 vs 15,663.14 packets/s for matched test configuration. Check newest reports rather than assume these counts are final.

## Approved implementation batches

**M0 closeout → Shot 1 [M1 + M2] → Shot 2 [M3 + M4] → final Shot [M5 + M6].**

Each paired shot may share one Codex master prompt **but each individual milestone has its own PASS / FAIL / INCONCLUSIVE / BLOCKED / NOT_VALIDATED gate**. No milestone may borrow another's evidence to claim autonomous protection, deception effectiveness, adaptation success or performance.

Internal execution: **Inspect → GSD Discuss → Plan → Execute → unit/contract tests → integration tests → separately approved isolated live qualification → Verify → raw evidence freeze → Ship**.

M1 detector must use an independently sealed benign/held-out evaluation and frozen validation-only thresholds. M2 should use isolated replaceable deception components, preserve sessions and verify isolation before any REDIRECT. M3 cannot claim or run adaptation hypothesis testing without approved RQ3 protocol/held-out/leakage and benign-safety gate; M4 can test nonadaptive accepted paths while M3 remains blocked. M5 needs traceable measured results, not fabricated plots. M6 laptop + M5StickC Plus2/hotspot topology must demonstrate actual capture/control placement; do not assume traffic visibility. No Jetson/JetPack/ARM64 deployment required.

## Next-session / Codex startup checklist

1. Read this index, active roadmap and newest STATE continuation, then verify branch, SHA, `git status`, local dirty manuscripts and open/pending Codex changes. **Never force-reset or overwrite ongoing M0 work.**
2. Verify M0 report, hashes and durability of raw evidence (especially files previously under `/tmp`). If incomplete, complete **only M0**.
3. Confirm accepted research gates and RQ3 status, then inspect implementation and design a scoped M1+M2 batch without silently enabling production firewall or claiming model accuracy.
4. Every new privileged action needs **fresh, action-specific operator authorization** and exact namespace/interface/command/TTL/watchdog/rollback/host baseline. Rootless tests are not kernel action qualification.
5. Record each experiment's ID + commit + config + dataset/workload/hash + seed + environment + raw outputs; preserve failures, publish figures from measured data only.
6. Before shipping: update active roadmap M-status, STATE current-section, acceptance/limitations and claim-evidence ledger; commit and push scoped changes; report actual test failures and blocked approvals.
7. When documentation conflicts, distinguish **historical** from **current** and **engineering scope** from **scientific authority**. Stop on unresolved scientific contradiction.

## Explicit exclusions and claim discipline

No Jetson deployment; no uncontrolled host LAN/Internet mutation; no ARP spoofing as preferred scientific capture; no fake alert results; no calling DROP VLAN isolation; no claiming IF/AE agreement calibrated confidence; no treating vendor-risk guesses as exact CVE/CVSS; no mixing malicious honeypot data into trusted-benign normality training. Prior RQ1 H1 NOT_SUPPORTED, RQ2 H2 SUPPORTED and RQ4 frozen results remain unchanged. RQ3 remains deferred.

**This index summarizes current control decisions; it is not an operator authorization, a grant of research approval, or a claim that M0 has passed.**
