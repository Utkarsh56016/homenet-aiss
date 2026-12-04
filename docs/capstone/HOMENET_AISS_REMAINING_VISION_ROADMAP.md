# HomeNet-AiSS — Remaining Vision and Milestone Control

**Decision date:** 2026-12-04  
**Status:** ACTIVE ENGINEERING CONTINUATION ROADMAP (not a research-gate approval)  
**Target:** Linux x86_64 laptop demonstration; no Jetson/JetPack/ARM64 deployment  
**Read with:** `.planning/STATE.md`, `.planning/ROADMAP.md`, research methodology/gates, `docs/capstone/final-report/ACCEPTANCE_MATRIX.md` and `LIMITATIONS.md`.

## Non-negotiable end state

HomeNet-AiSS is **not complete** merely because an operational anomaly monitor, isolated BLOCK/RATE_LIMIT drivers and dashboard are present. The original capstone vision requires experimentally defensible **detection → contextual decision → supervised autonomous defence → deception/honeypot evidence → governed adaptation → re-evaluation**, demonstrated on the laptop in a controlled network. The integrated capability must never be claimed functional, effective or autonomous until separately tested.

**Source priority:** The research roadmap/gates control scientific methodology, RQs and claims; this file controls the *remaining engineering delivery sequence*. Existing frozen outcomes and immutable experiments are not reopened by engineering milestones.

## Verified/reported engineering baseline (2026-12-04)

- Branch `feat/issue16-operational-complete`; observability baseline commit `7cbc5be1fe197d5d8e249e6432f72932369a6f70`. Verify current HEAD and latest Codex evidence before the next phase; this is not a fixed future HEAD.
- Stage-A bounded live packet capture: previously qualified.
- Separate `LIVE_OPERATIONAL_V1` bounded 18-feature Isolation Forest, policy proposals, safe supervised laptop service, artifact verification, SQLite, versioned read-only APIs, telemetry and capture-readiness barrier: engineering implemented/tested.
- Namespace-only nftables BLOCK: previously measured 3/3 → 0/3 → 3/3; tc RATE_LIMIT: 100/100 → 15/100 → 100/100. Both are **scoped isolated action-layer tests**, not evidence of detector-triggered defence.
- tc controller-death recovery qualified. BLOCK watchdog cleanup/object absence qualified, but controller-death containment interval was **INCONCLUSIVE** (1/3 replies).
- Observability rootless 172 passing; isolated Torch full run 475 passing / 41 failing (36 missing or integrity-invalid historical artifacts; 5 scikit-learn environment pin mismatch). Recheck newer evidence.
- Engineering model effectiveness: **NOT_VALIDATED**. Genuine detector-triggered containment: **NOT_VALIDATED**. Default enforcement: `SIMULATED_OFFLINE`, `NOT_AUTHORIZED`, worker inactive.
- Frozen canonical 115-feature B6-B2: **NO-GO**; never silently reconnect it to the independent 18-feature operational model.
- Research RQ1: H1 NOT_SUPPORTED; RQ2: H2 SUPPORTED; RQ4 findings closed; RQ3 adaptation DEFERRED and requires separate protocol approval.

## Ordered remaining milestones

| ID | Milestone | Entry | Exit evidence / acceptance | Status |
|---|---|---|---|---|
| **M0** | Observability stabilization and durable report evidence | Existing operational baseline | API/data provenance consistent; trustworthy capture readiness; regressions classified; benchmark raw evidence durable and hashed; teammate handoff accurate | **IN PROGRESS** — pending Codex cleanup report |
| **M1** | Trusted-benign detector evaluation and supervised autonomous defence integration | M0 closed; isolate owned lab; approved action contract | Sealed train/validation/held-out sessions, false-positive/attack-variant metrics where data permits; frozen model/threshold; genuine packet→score→policy→authorization→kernel effect→rollback→receipt trace. Unvalidated scores may **propose**, never trigger uncontrolled blocking | **NOT STARTED** |
| **M2** | Isolated deception and honeypots | M1 safety interfaces; separate deception threat/isolation contract | IoT-like SSH/Telnet and HTTP profiles if approved; isolated services, audit of interactions, session/event correlation; independently approved REDIRECT with before/after evidence, no protected-network reachability | **NOT STARTED** |
| **M3** | Governed deception-assisted adaptation | M2 evidence; explicit reopening and approval of deferred RQ3 protocol | Confirmed-adversarial provenance, separate adaptation mechanism, immutable candidate and baseline, frozen held-out variants, before/after effect and benign FP impact; rollback of harmful updates | **GATED — RQ3 DEFERRED** |
| **M4** | Integrated closed-loop and failure testing | M1–M3 engineering where approved | Controlled full chain: detection→decision→defence/deception→evidence→governed update→re-evaluation, restart/failure/action conflicts, isolation and rollback; unsupported branches labeled separately | **NOT STARTED** |
| **M5** | Reproducible research/systems evaluation and reporting | Relevant experiments approved and implemented | IDs, commits, configs, seeds, artifact/data hashes, raw output, held-out evaluation, baselines and ablations, CPU/RAM/throughput/latency/drop/recovery metrics, statistics, figure scripts and claim-to-evidence ledger | **NOT STARTED for remaining vision** |
| **M6** | Dashboard and laptop physical demo | Stable truth-preserving operational APIs; tested functionality | Real status for capture/model/actions/watchdog/honeypot/adaptation, clear LIVE/REPLAY/SIMULATED/UNKNOWN badges; verified laptop + M5StickC Plus2/hotspot topology and repeatable demo; no fabricated alerts | **NOT STARTED** |

Milestones can deliver a **partial or negative result**; do not declare PASS where gates remain BLOCKED/NOT_VALIDATED. Dashboard design may proceed with stable APIs, but cannot substitute for M1–M5 implementation and validation. The near-term sequence after current Codex output: **close M0 → inspect evidence → scope M1 via GSD Discuss/Plan → Execute/Verify/Ship → repeat for M2–M6**. No broad unreviewed rewrite.

## Safety, methodology and scope locks

1. Laptop-only deployment; **no Jetson Nano, JetPack or ARM64 delivery/benchmarking**. Historical evidence remains intact. Physical device/hotspot demo is M6, not current work.
2. Scoped root/sudo only after **fresh action-specific, operator-approved** identity, resources, commands, TTL, independent rollback and host-baseline evidence. No host firewall, Wi-Fi/VPN/DNS/default-route manipulation or public targets.
3. Baseline benign normality learning is separate from malicious honeypot evidence. No blind honeypot-driven IF/AE retraining. If RQ3 remains deferred, M3 can only deliver gated tooling/prototypes without a supported adaptation research claim.
4. Do not tune thresholds on final test data; don't label IF/AE agreement calibrated confidence; manufacturer-risk heuristic is not exact CVE/CVSS; DROP is BLOCK/CONTAIN, not VLAN isolation.
5. Don't invent novelty, attack detections, dataset properties, timings, plots, figures or significance. Preserve negative runs and raw evidence. Engineering Ship != research evidence supported.
6. Each claimed result must trace: research gap → RQ/hypothesis → implementation → experiment ID + exact commit + config + dataset/hash + seed/environment → raw evidence → statistics → finding → manuscript claim.
7. In isolated-lab experiments, differentiate forced action-layer qualification from **genuine detector-triggered action**. Default service is non-enforcing until separately validated/approved.
8. Never introduce deception networking that exposes protected host/network resources; prove containment and recovery.

## Future chat / Codex startup protocol

1. Read **this file**, `.planning/STATE.md`, `.planning/ROADMAP.md`, relevant research gates/roadmap, `docs/capstone/final-report/ACCEPTANCE_MATRIX.md`, `LIMITATIONS.md` and latest issue/commit/evidence. Verify current branch/HEAD, dirty worktrees, and whether Codex has unpushed modifications.
2. State **current M milestone and gate**, verified evidence, blockers, and next scoped GSD task before coding.
3. Never treat the old GSD August Phase 0–6 roadmap as newer than this dated implementation-continuation decision. Do **not** silently modify the old scientific research contract.
4. When finishing a milestone, update this table, `.planning/STATE.md` and the claim/evidence matrix with actual acceptance, keeping blocked gates visible. Commit changes for future chats.
5. If current source, previous acceptance, and scientific gates conflict: stop and reconcile explicitly, not by making a test green.
