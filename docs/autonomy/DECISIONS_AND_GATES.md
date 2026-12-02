# Autonomous-defence decisions, gates and conflict register

**Snapshot:** 2026-12-03, compiled from inspected code/docs at `8aa25e9e1983127581f88f1cc2ab8526122745d1` and operator-provided Milestone A/S9 outputs. Local raw evidence was not copied to Git or independently opened here.
**This is a status/decision ledger, not a research or actuation authorization file.**

## Accepted and pending lanes

| Gate | Current status | Evidence boundary / next check |
| --- | --- | --- |
| Frozen offline IF/AE, P0/P1/P2 | ACCEPTED for approved **offline fixtures only** | `OFFLINE_DEMO` with `SIMULATED_OFFLINE`; not a live detector. |
| S9 laptop panel | TERMINAL-ONLY EVIDENCE ACCEPTED by operator | 54-file `SHA256SUMS` checked; no screenshots collected despite original runbook requesting them. |
| A rootless supervisor | ROOTLESS PASS reported | 158 passing tests, injected driver, 25 sessions across restart. |
| A real supervisor | **BOUNDED LAB ACCEPTED by operator** | 69-file sealed run: 23 sessions, 12 real owned ICMP packets, 20-minute observed service uptime, 0 failed sessions, old 21 session hashes unchanged across restart. |
| B0 data/research contract | **DOCUMENTATION COMPLETE / FEATURE-ONLY ENGINEERING REVIEWED** | `607d821f`; proposed 5-second `B_DEVICE_WINDOW_V1`, independent event time, device binding and coverage abstention. [Review and B1 scope](B0_REVIEW_AND_B1_HANDOFF.md). No model-science, acquisition or live-inference authorization. |
| S5/S6 canonical 115-feature compatibility | NO-GO | Historical feature semantics, packet event time and device binding unresolved. |
| B1/B2/B3 new live-window detector | NOT IMPLEMENTED/NOT ACCEPTED | Rootless B1 feature-only implementation is the next reviewed engineering step; B2 collection/training and B3 live shadow inference require independent acceptance. |
| C autonomous shadow policy | NOT IMPLEMENTED | No continuous authorized live model scores to consume. |
| R3-2C disposable kernel mechanism | PASS for disposable test | 3/0/3 reachability in isolated temporary namespace; NOT production action-worker qualification. |
| D automatic lab containment | NOT AUTHORIZED | Production worker inactive and no S8 policy bridge approved. |
| E deception / F adaptation | DEFERRED / NOT ACCEPTED | RQ3 remains deferred; separate research gate needed. |
| G long-duration operational system | NOT ACCEPTED | 20 minutes is not 24/7; kernel capture loss and rotation gap loss unmeasured. |

## Immutable scientific status

- Governed RQ1/H1: **not supported** under its accepted offline experiment.
- Governed RQ2/H2: **supported** within the accepted offline policy comparison scope.
- RQ3: **deferred**.
- RQ4: accepted frozen x86/offline systems findings; no measured Jetson performance.
- V1 lab-shadow missed its held-out attack case; V2 flagged 10/28 held-out benign windows. Both are experimental shadow studies, **not** accepted live auto-blocking inputs.
- A new B2 live-detector research program must be separated from frozen RQ1/RQ2 results unless a documented reviewed methodology amendment explicitly maps its questions and claims. Do not turn engineering results into research confirmation.

## Decision IDs

| ID | Decision | Basis | Consequence |
| --- | --- | --- | --- |
| AD-001 | Use isolated Linux x86_64 laptop as active testbed; Jetson target historical/deferred. | Hardware scope amendment; operator accepted S2–S9/A runs. | No physical ARM performance claims. |
| AD-002 | Preserve independent B5 capture, frozen offline IF/AE, V1/V2 shadow, and disposable nftables lanes. | Known incompatible input semantics and separate safety approvals. | No fabricated end-to-end autonomous bridge. |
| AD-003 | A accepted only as bounded real **observation**, not 24/7 network defense. | 20 min, 23 sessions, 12 ICMP observations, restart hashes, no independent loss measurement. | B0 feasibility review complete; B1 rootless feature-only next, sustained-load checks later under G. |
| AD-004 | B0 evaluates a **new, separately versioned live-window model route** alongside the canonical N-BaIoT archaeological path. | 2018 115-vs-100 semantic mismatch, missing independent oracle, V1/V2 false-negative/false-alarm issues. | Provisional option, NOT approval to train, deploy, retune or claim superiority. |
| AD-005 | New controller must use `MONITOR_ONLY -> SHADOW -> LAB_ARMED -> AUTO_LAB` transitions with explicit authority and fail-closed recovery. | Safety requirement, not current implemented behavior. | No AUTO_LAB before B3/C validation plus R3 actuation approvals. |
| AD-006 | Keep all evidence, failure attempts and the manuscript provenance unchanged. | Reproducibility and paper traceability. | No edits to evidence roots, science freeze, accepted code gates. |
| AD-007 | B0 feasibility documentation is complete; B1 may proceed solely as a rootless feature-only engineering increment. | Pushed `607d821f` architecture, protocol and feasibility review; [scope review](B0_REVIEW_AND_B1_HANDOFF.md). | Strict provenance/abstention; no live connection, training, model inference, R3 approval or research claim. |

## Outstanding source contradictions

1. **GSD vs current runtime:** older `.planning/ROADMAP.md` and some `.planning/STATE.md` sections still refer to original Jetson and prior S1/S2 checkpoints; newer S9/A evidence supersedes **engineering execution status**, not scientific outcomes. These historical records are not automatically corrected or deleted.
2. **Legacy architecture vs implementation:** `architecture_fixed.md` depicts Redis, Cowrie, Jetson, 5-tuple flow construction and broad isolation concepts; current code has an isolated x86 monitoring/fixture-demo product and *separately gated* action paths. Treat original architecture as historical target, not deployed inventory.
3. **115 vs 100 and feature classification:** source audit reports 100-feature public reference, 115 frozen schema, 2018 provenance unknown, HH/HpHp std/variance and radius questions, and 70/35/10 narrative vs 90/15/10 machine matrix discrepancy; do not silently reconcile.
4. **Timing:** B5 `PacketParser.parse` stamps processing time rather than authenticated packet event time; missing guarantee matters to any damped statistics or window-based detector.
5. **GSD instruction conflict:** installer-managed `AGENTS.md` GSD block includes generic task-selection guidance; user-established capstone workflow deliberately uses GSD for substantial Codex increments. Preserve managed block; project-specific workflow is recorded in [WORKFLOW.md](WORKFLOW.md). Human/tool compatibility review required rather than deleting managed instructions.

## Future review checkpoints

- [x] B0 primary data-source inventory and proposed feature/protocol review **documented**; scientific validation/authorization not granted
- [ ] B1 feature-only implementation accepted after independent golden fixture and negative tests
- [ ] B1 schema/window/device/time semantics validated from independent fixtures
- [ ] B2 benign false-alert and malicious detection held-out evaluations, resource costs and uncertainty approved
- [ ] B3 real monitored source to shadow model scores with complete lineage, zero actuation
- [ ] C shadow policy safety and benign-cost analysis accepted
- [ ] S8 production worker independently reviewed and R3 exact-rule actuation approved
- [ ] D autonomous lab action with before/during/after, TTL, crash, rollback and host-preservation evidence
- [ ] E/F RQ3 re-scope reviewed before deception or adaptation trials
- [ ] G longitudinal/load/kernel-loss, operational failure modes and claims package completed

For any gate update: write an evidence-backed dated **append-only** entry (what, commit, run IDs, raw hash, reviewer, independent limitations), adjust the current status table, and add a PR. A passing build/test job does not approve research or actuation.
