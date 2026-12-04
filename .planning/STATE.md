---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
current_phase: B6B1
current_phase_name: clean-room-afterimage-core-reference-parity
status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED
stopped_at: Phase B6-B1 Clean-Room AfterImage Core Reference Parity Accepted (B6-B2 Awaiting Human Authorization)
last_updated: "2026-08-20T18:57:00.000000+00:00"
last_activity: 2026-08-20
last_activity_desc: Completed Phase B6-B1 clean-room AfterImage core implementation and independent reference oracle parity validation. 674 primitive comparisons evaluated against the corrected oracle within the predeclared tolerance. Status B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED.
progress:
  total_phases: 12
  completed_phases: 6
  deferred_phases: 2
  pending_phases: 4
---

# Project State: HomeNet-AiSS

> **CURRENT STATUS ENTRYPOINT (2026-12-04):** [Control Repository Index](../docs/capstone/CONTROL_REPO_INDEX.md) and [Remaining Vision Roadmap](../docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md). **M0 is complete; M1 + M2 rootless engineering is delivered, while isolated qualification/effectiveness remain blocked or not validated.** The historical GSD YAML and older B6-B1 / Jetson sections below are retained as snapshots and are not the current development task. Next batches: **M3+M4 → M5+M6**, each with separate acceptance gates.

## Current offline engineering acceptance (2026-11-29)

DRY_RUN_CORE_ACCEPTED for the tested offline engineering scope; evidence and independent gate status are recorded in `docs/capstone/FINAL_CAPSTONE_READINESS.md` and `TEST_EVIDENCE.md`. Synthetic OOD remains unapproved, B6-B2 remains NOT_AUTHORIZED, and no live enforcement or Jetson performance claim is made.


## Project Reference

See: .planning/PROJECT.md (updated 2026-08-14)

**Core value:** Produce defensible, reproducible evidence for whether a contextual detector-consensus-aware response policy reduces unnecessary IoT containment while preserving attack-containment effectiveness on edge-constrained home-network infrastructure.
**Current focus:** Capstone Completion & Live Testbed Demonstration Roadmap (Phase B6-B1 Clean-Room AfterImage Core)

## Current Position

Phase: B6-B1 (clean-room-afterimage-core-reference-parity) — PARITY ACCEPTED
Status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED (B6-B2: NOT_AUTHORIZED)
Last activity: 2026-08-20 — Phase B6-B1 clean-room core implemented and validated against the corrected reference oracle (674 comparisons within predeclared tolerance).

Progress: ░░░░░░░░░░ [██████████] 100% of approved offline research scope; Phase B6-B1 reference parity accepted.

## Execution State Summary

- [Phase 00]: Complete & Closed.
- [RQ1]: RQ1 is CLOSED with APPROVED_INTEGRATED_EVIDENCE_COMPLETE. Governed H1 is NOT_SUPPORTED.
- [Portability]: ARM64 Linux Userspace Portability is COMPLETE with APPROVED_VALID_WITH_DOCUMENTED_POST_RUN_DERIVED_SUPPLEMENT. Physical Jetson resource benchmark is DEFERRED_HARDWARE_UNAVAILABLE.
- [RQ2]: RQ2 is CLOSED with APPROVED_INTEGRATED_EVIDENCE_COMPLETE. Governed H2 is SUPPORTED.
- [RQ3]: RQ3 remains DEFERRED.
- [Capstones B1-B3]: B1, B2, B3 ACCEPTED under SIMULATED_OFFLINE action mode.
- [RQ4 Extension]: Primary Attempt 004 accepted, systems envelope characterized, findings frozen under research/findings/rq4/RQ4-FINDING-FREEZE-20260820-001.json. Gate is RQ4_CLOSED_WITH_FROZEN_FINDINGS.
- [Capstone Completion Lock (Phase B4 Final)]: ACCEPTED_AND_CLOSED (37 source requirements mapped across Proposal Objectives and PRD FRs/NFRs: 16 verified, 3 not live-validated, 9 design-only, 6 not implemented, 3 deferred).
- [Phase B5 (Live Ingestion & Device Identity)]: ACCEPTED_AND_CLOSED (ENGINEERING_INCREMENT_ACCEPTED).
- [Phase B6-A (Live 115-Feature Semantic Compatibility Lock)]: ACCEPTED_AND_CLOSED (B6A_CORRECTIVE_REVIEW_COMPLETE, Disposition: B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK).
- [Phase B6-B1 (Clean-Room AfterImage Core & Reference Oracle)]:
  - Status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED.
  - Reference Baseline: ymirsky/Kitsune-py commit 28a654b5 (AfterImage.py) / f3cef35c (netStat.py).
  - Parity Result: 674 comparisons within predeclared rtol=1e-12 and atol=1e-12 (maximum relative error 3.62e-14); some primitives bit-exact. Attempt 001 and its 432/432 claim were invalidated; see research/compatibility/b6b1-attempt-history.md.
  - B6-B2 Authorization: NOT_AUTHORIZED (full 115-vector packet adapter and detector inference remain pending authorization).
- [Manuscript Fast-Track (PAPER-PASS-FINAL-01)]: PAPER_PASS_FINAL_01_EVIDENCE_AND_PROMPTS_READY (Reconciled all registries, 10 reproducible tables T1-T10, 8 figures F1-F8, 15 claims, 17 prohibitions, 30 blocks, 10 constrained Claude prompt packs; status MANUSCRIPT_IN_PREPARATION).

## Pending Todos

- Await human authorization for B6-B after B6-A corrective review.

## Blockers/Concerns

- [Physical Jetson] Physical hardware validation remains DEFERRED_HARDWARE_UNAVAILABLE. Live demo will execute on verified x86 host.
- [115-Feature Extractor] Live demo requires AfterImage-equivalent per-packet stream-statistics adapter in Phase B6 to bridge live packets to frozen model input dimensions (B6-B implementation awaiting human authorization).

## Deferred Items

| Category | Item | Status | Deferred At |
|---|---|---|---|
| Hardware validation | Physical NVIDIA Jetson Nano hardware resource benchmarking | DEFERRED_HARDWARE_UNAVAILABLE | 2026-08-17 |
| Research | RQ3 (Self-learning / adaptation) | DEFERRED | 2026-08-15 |
| Productization | Dashboard/cloud/SIEM/mobile/IAM, Kubernetes, and production VLAN orchestration | v2 | 2026-08-14 |
| Research extension | Broad transfer claims, production-grade CVE attribution, and large-scale residential deployment | v2 | 2026-08-14 |

## Dry-run release candidate engineering follow-up (2026-11-29)

Core acceptance remains pending saved browser screenshots and completion of the required browser/recovery matrix. A separate isolated 274-test regression and clean-wheel offline service/restart check passed; see `docs/capstone/TEST_EVIDENCE.md`. The synthetic OOD protocol remains proposed and B6-B2 remains NOT_AUTHORIZED. This engineering status changes no frozen research outcome.

## B6-B2 semantic qualification increment (2026-12-04)

Scoped offline engineering authorization is recorded in
`research/gates/b6b2-engineering-authorization-20261203.json`. The complete
115-position mapping and pinned AfterImage comparison are recorded in
`research/compatibility/b6b2-semantic-mapping.md`,
`research/compatibility/b6b2-oracle-results.json`, and
`docs/capstone/B6B2_PROVENANCE_DOSSIER.md`; the signed decision record is
`research/gates/b6b2-semantic-qualification-20261204.json`.

**Status:** `B6B2_CANONICAL_SEMANTIC_QUALIFICATION_NO_GO`.

The engineering adapter remains available only as
`ENGINEERING_UNQUALIFIED`; `STRICT_CANONICAL` remains fail-closed. Frozen-model
packet inference, live capture, S8 activation, and enforcement remain disabled
and unauthorized. This increment changes no frozen model, threshold, dataset,
manuscript finding, or prior evidence.

## LIVE_OPERATIONAL_V1 engineering increment (2026-12-04)

`LIVE_OPERATIONAL_V1` is a separately governed engineering path. It uses a
bounded five-second flow/window extractor over B5 packet metadata, a newly
versioned Isolation Forest baseline, a separate SQLite operational event store,
and read-only API/dashboard telemetry. The timestamp origin is explicitly
`B5_APPLICATION_OBSERVATION_UTC`; no kernel timestamp or N-BaIoT equivalence is
claimed.

Status: `ROOTLESS_INTEGRATION_PASS_LIVE_SOURCE_PENDING`.

The operational path is never connected to the frozen 115-feature IF/AE engine,
the accepted offline decision store, or S8 enforcement. Records are labeled
`LIVE_PACKET_OBSERVATION` with `ENGINEERING_ONLY`, `SIMULATED_OFFLINE`, and
`NOT_AUTHORIZED` boundaries. Live acquisition, threshold tuning, privileged
networking, and containment require separate operator authorization.

## R3 LIVE_SOURCE qualification readiness (2026-12-04)

Rootless qualification instrumentation now records process/executable identity,
pre-enqueue ordinals, raw-frame digests, application observation timestamps,
queue drops, duplicate/gap evidence, bounded drain state, and immutable JSON
evidence. Unsupported capture-time timestamps and kernel-loss counters remain
`UNKNOWN`; such sessions are explicitly `INCONCLUSIVE`.

Status: `R3_PROCEDURE_READY_BLOCKED_NOT_AUTHORIZED`.

The disposable topology, preflight, watchdog, rollback, and authorization
template are reviewable, but no namespace, capture socket, traffic generator,
firewall, or production worker has been executed. `LIVE_SOURCE_QUALIFIED`
remains pending a completed immutable operator authorization and observed
evidence package.

The R3 Stage-A tooling now enforces a two-stage authorization boundary:
`PreCreationApproval` gates only the exact disposable namespace/argv plan;
`PostCreationIdentitySeal` binds actual inodes, interfaces, routes, capture
provenance, watchdog and cleanup identities before capture. Rootless topology
planning, fail-closed gating, callback wiring, and immutable templates are
covered by `tests/test_r3_authorization.py` and `tests/test_r3_stage_a.py`.
No privileged operation or live packet capture has been executed.

## R3 Stage-A authorized execution attempt (2026-12-04)

Experiment `R3-STAGE-A-20261204-zwx2lfwm` was authorized in the operator task
message and reached read-only preflight at commit
`2a422ca2031cd85fda47034800ff4be7b121faa3`. No namespace, veth, route,
forwarding, capture socket, traffic probe, or firewall operation was executed.
Preflight stopped because non-interactive sudo required a password and the host
nftables baseline could not be read without privilege. Immutable evidence is
preserved at `/home/mishaz/HN-AISS-R3-STAGE-A-20261204-zwx2lfwm` with
`preflight.json` SHA-256
`2aaf56b809301a0ea6297ad7d16b8340dba05a1d9269efe616283fd3fb6eed5c`.

Status: `R3_STAGE_A_PREFLIGHT_BLOCKED_LOCAL_PRIVILEGE_UNAVAILABLE`.
`LIVE_SOURCE_QUALIFIED` remains pending; no inference or dashboard evidence
was generated by this attempt.

## R3 Stage-A live qualification (2026-12-04)

Authorized experiment `R3-STAGE-A-20261204-yI2oVA` executed at commit
`3f5325d5dce6efeaefe3f41a3bcbc2856c7686b3` using the reviewed disposable
source → gateway → receiver topology. Pre/post host links, addresses, routes,
and nftables snapshots were unchanged; 3/3 ICMP checks passed before and
during capture; owned namespaces, veths, and capture processes were removed
and the 70-file evidence manifest verified.

The bounded B5 capture delivered and durably persisted 2 packets with zero
application queue drops and zero parse errors. One operational 18-feature
Isolation Forest event reached SQLite and the read-only API/dashboard fixture;
policy remained `MONITOR`, `SIMULATED_OFFLINE`, and `NOT_AUTHORIZED`.

The immutable decision is `LIVE_SOURCE_INCONCLUSIVE`, not qualified: only 2 of
3 probe frames were observed, B5 capture timestamp support/precision and kernel
drop counters are `UNKNOWN`, and the sealed venv executable path differed from
the process `/proc/self/exe` path. Evidence:
`/home/mishaz/HN-AISS-R3-STAGE-A-20261204-yI2oVA`.

## R3 Stage-A corrective qualification (2026-12-04)

Corrective experiment `R3-STAGE-A-20261204-tBZ5bY` executed at commit
`9962ca6f28d433f47f971d3c847257cfd91191bb` under a fresh authorization bundle.
The instrumented socket emitted a readiness record before traffic release.
Three source ICMP transmissions were correlated to receiver packets with
sequence IDs 1, 2, and 3; all three were durably observed with ordinals 1–3,
zero application queue drops, and Linux `PACKET_STATISTICS` reporting three
packets and zero kernel drops. Native Scapy `L2ListenSocket` proved
`SO_TIMESTAMPNS_KERNEL`, `CLOCK_REALTIME`, and nanosecond precision.

The canonical executable (`/usr/bin/python3.14`) and Scapy library path/hash
matched the process and post-creation seal. One expected five-second
operational feature window produced one IF score, simulated policy decision,
SQLite event, and read-only API/dashboard record. Host links, addresses,
routes, and nftables were unchanged; cleanup and the 73-file evidence manifest
passed.

Decision: `LIVE_SOURCE_QUALIFIED` for this bounded passive Stage-A source only.
This does not qualify the canonical 115-feature path, authorize S8, or claim
attack-detection effectiveness or containment. Evidence:
`/home/mishaz/HN-AISS-R3-STAGE-A-20261204-tBZ5bY`.

## R3 Stage-A final passive qualification (2026-12-04)

The final authorized bounded passive run is recorded in
`docs/capstone/M1_M2_STAGE_A_ACCEPTANCE_20261204.md`.

Experiment `R3-STAGE-A-20261204-gzlkqklc` ran at commit
`a58147a47c1e060f008b1ee59d5b34169ae0662c` in the approved disposable
source → gateway → receiver topology. Five source ICMP requests (sequences
1–5) were all durably observed on receiver `ha-r0`, with kernel timestamp
support, five kernel packets, zero kernel drops, zero application drops,
zero parse errors, no duplicate or ordinal/sequence gaps, and a verified
capture-ready barrier. Three of three probes passed before and five of five
passed during capture. The independent watchdog expired at the 30-second
deadline, removed only its claimed resources, and persisted a `CLEANED`
receipt. Post-cleanup namespaces are absent and the canonical host digest is
equal before and after. The immutable evidence manifest is
`12848e0661e6b888ddc172de9bb79e82a37333627150aa1fbdcd5fe749c5e4e4` at
`/home/mishaz/HN-AISS-M1-M2-STAGE-A-20261204-gzlkqklc`.

Decision: `LIVE_SOURCE_QUALIFIED` for this bounded passive Stage-A source
only. Canonical B6-B2 remains NO-GO; no detector-effectiveness, enforcement,
production-worker, or M3/M4 claim follows from this run.

## Final operational backend integration (2026-12-04)

The operational 18-feature detector now has a typed, fail-closed
detector-to-action boundary in `src/homenet_aiss/operational_v1/action_boundary.py`.
Inference records remain `SIMULATED_OFFLINE` and `NOT_AUTHORIZED`; action
lifecycle transitions are persisted in a separate SQLite table and exposed
read-only at `/v1/operational/actions`. The reviewed S8-1B nftables transport
and supervised worker are available as an independently gated operator seam,
with a rootless adapter for fake-backend tests only. No production worker,
firewall rule, namespace mutation, or policy-triggered live action was run.

Status: `OPERATIONAL_BACKEND_ROOTLESS_PASS_STAGE_B_BLOCKED`.
See `docs/capstone/FINAL_OPERATIONAL_BACKEND_ACCEPTANCE.md` for the acceptance
matrix and exact preflight boundary. Canonical B6-B2 remains NO-GO.

## Issue #16 completion increment (2026-12-04)

Added an explicit operational score-to-risk policy, a namespace-local `tc`
RATE_LIMIT transport with owner-scoped read-back/rollback, action-specific
authorization validation, and the safe CLI `actions`/`logs` surfaces. Rootless
BLOCK, RATE_LIMIT, watchdog, persistence, API and lifecycle seams remain
passing. No Stage-B kernel action was executed: the required fresh approval
must bind exact namespace/interface identities, owner, TTL, timeout evidence,
watchdog, rollback and host snapshots.

Status: `ISSUE16_STAGE_B_BLOCK_RATE_LIMIT_PASS_DETECTOR_VALIDATION_PENDING`.

## Final laptop operational acceptance increment (2026-12-04)

Added `tc_worker.py`, a durable independently runnable lease/watchdog worker
for the namespace-local RATE_LIMIT transport. Rootless lifecycle, duplicate,
foreign-owner, partial-apply and startup-race tests pass.

Fresh disposable qualification at commit `c933c5272fcbdbb9850f63dd9c73bf31908e08a7`
used a new action owner and 12-second TTL. The receiver ingress police rule
changed a 100-packet ICMP workload from 100/100 delivered to 15/100, with tc
read-back reporting 85 drops and 122800 bytes. The intent-writing controller
was SIGKILLed after `ACTIVE`; the separate watchdog removed the owned
filter/qdisc, restored 100/100 delivery, and persisted
`OBJECT_ABSENCE_VERIFIED`. Evidence:
`/tmp/homenet-aiss-stageb-tc-copYGL` (SHA256SUMS digest
`3212169ce3c61529132806303a7cfcda5d4c261db0fa10814d54d6310f89d0b6`).

Detector effectiveness remains `NOT_VALIDATED`: the available artifact is
trained from the controlled Stage-A baseline and explicitly marks
`NOT_N_BAIOT_REPRODUCTION`; no independently sealed held-out operational data
is available. Genuine detector-triggered containment remains unvalidated.

## Issue #16 Stage-B BLOCK qualification (2026-12-04)

At commit `6829547d717bbfe6eb0b1c8f99c0554b6b8c456d`, an action-specific
approval bound the reviewed receiver namespace (`4026533203`), host identity,
owner token, 10-second absolute expiry, topology hash, timeout evidence and
emergency review. The disposable source→gateway→receiver topology passed
3/3 ICMP before apply, 0/3 during the receiver-only nftables BLOCK, and 3/3
after exact owned-table rollback. The journal ended in
`OBJECT_ABSENCE_VERIFIED`; receiver read-back was metainfo-only after cleanup.
Host links/routes/rules were exact, host nftables were structurally identical
when dynamic counters were ignored, and all owned namespaces were removed.
Immutable evidence: `/tmp/homenet-aiss-stageb-N9bHfv` (SHA256SUMS digest
`70adff9c99cda8817d561b093fc33f0e9487a87dce9467fe98fae7be8aef521a`).

This is a scoped disposable BLOCK result only. RATE_LIMIT was not run;
independent crash-surviving watchdog behavior and live detector-triggered
actions remain pending and unauthorized. Canonical B6-B2 remains NO-GO.

## Issue #16 final BLOCK watchdog qualification increment (2026-12-04)

A fresh action-specific approval created a new disposable source → gateway →
receiver topology and bound owner `eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee`, the
actual receiver namespace inode, host identity, topology digest, kernel-timeout
evidence, emergency review and a 12-second absolute expiry. The independent
watchdog observed the journal transition `QUEUED → INSTALLING → ACTIVE`, then
the controller was SIGKILLed. It removed the owned nftables table and persisted
`OBJECT_ABSENCE_VERIFIED`; receiver connectivity was restored and the host
comparison passed for links, addresses, routes, rules, structural nftables,
namespace inventory and owned-resource absence.

Evidence is immutable at `/tmp/homenet-aiss-stageb-block-watch-Ewe8Pu` with
SHA256SUMS digest
`e54538f85b455fa997106ccc11630e7914fb9385710b80e6c6b1bd5e1021e209`.
The recovery mechanics are accepted as a scoped disposable watchdog result.
The three-packet during probe observed one reply (1/3), so the containment
interval is explicitly `INCONCLUSIVE`; the prior static BLOCK evidence at
`/tmp/homenet-aiss-stageb-N9bHfv` remains the authoritative 0/3 traffic-effect
qualification. This does not qualify detector-triggered containment or enable
the production worker.

## P0 software integration and stabilization (2026-12-04)

The operational backend now has a real supervised process lifecycle in
`src/homenet_aiss/operator_runtime.py` and
`src/homenet_aiss/operational_v1/service.py`. `homenet-aiss` owns and verifies
PID/start-time/command identity, performs bounded stop/restart/recovery, removes
only stale self-owned metadata, and fails closed on startup errors. Modes are
explicitly `offline`, `operational-replay`, `passive-live`, and
`authorized-lab`; operational startup requires a verified model artifact and
passive/live capture additionally requires an exact R3 authorization bundle.

`operational_v1/provisioning.py` verifies artifact digest, schema, feature
names, preprocessing/model readiness and threshold provenance before load; it
never fits a model during startup. The operational API now reports versioned
runtime, capture, model, provenance, counter, policy, authorization, watchdog,
rollback and failure fields, with unsupported kernel drops represented as
`UNKNOWN`.

Rootless P0 lifecycle/model/API tests pass. All enforcement remains
`SIMULATED_OFFLINE` and `NOT_AUTHORIZED`; the operational detector remains
`NOT_VALIDATED` for effectiveness and the canonical B6-B2 gate remains
NO-GO. See `docs/capstone/FINAL_P0_OPERATIONAL_ACCEPTANCE.md`.

## Final observability stabilization and handoff (2026-12-04)

Added bounded thread-safe operational metrics, explicit B5 backend-start
readiness reporting, atomic metrics publication, and versioned read-only
health/status schemas. The report handoff is under
`docs/capstone/final-report/`, with a rootless synthetic overhead benchmark
and generated F12 figure. Metrics distinguish application queue drops and
unsupported kernel counters (`UNKNOWN`); they do not claim capture
completeness or detector effectiveness.

The scoped rootless verification command passed 175 tests, including replay/live
provenance regressions. The dependency-aware baseline full-suite rerun in an
isolated CPU-only Torch environment completed with 475 passed and 41 failed
(36 missing/integrity-invalid frozen inputs and 5 scikit-learn pin failures).
A separate environment with scikit-learn 1.9.0 resolved those five failures;
the exact committed-code rerun completed with 486 passed and 33 frozen
artifact/workload failures. Exact reports are
in `docs/capstone/final-report/FULL_SUITE_RESULTS.md` and
`FROZEN_ARTIFACT_INVENTORY.md`.
No privileged experiment was run in this increment. Detector effectiveness and genuine detector-triggered containment remain
`NOT_VALIDATED`; the production worker is inactive and `NOT_AUTHORIZED`;
canonical B6-B2 remains `NO-GO`.

Final rootless benchmark `HN-AISS-BENCH-20261204-002` was run against commit
`16c2f9bcbe452dfdbf92e6adbe259b53b69f4be1` using the sealed operational model
digest `0fb0e241c6b91233400b3dfedab1c7a0acd9461157e0476d57c3fa52a8ce16a7`.
Five repetitions of 500 synthetic metadata packets measured 15,860.14 pps
without telemetry and 15,663.14 pps with telemetry; this is overhead evidence
only, not live capacity or detector validation. API health latency was 4.249758
ms p50, 4.801719 ms p95 and 5.581190 ms p99 over 500 loopback requests.

## Final evidence and provenance cleanup (2026-12-04)

Copied benchmark runs, full-suite logs, and prior Stage-A/Stage-B evidence into
the ignored project-controlled archive `evidence/final-observability/`, with
tracked `README.md` and SHA-256 inventory. Originals were not modified. One
root-owned Stage-A session JSON remains unreadable to the ordinary user and is
explicitly recorded as a preservation gap; no substitute was generated.

Replay provenance was corrected: fixture/service replay vectors now use
`source_label=OFFLINE_REPLAY` and `source_provenance=OFFLINE_REPLAY`, while
actual authorized capture retains `LIVE_PACKET_OBSERVATION`/`ACTUAL_LIVE`.
The operational events API derives labels from stored records and reports
`MIXED`/`UNKNOWN` rather than defaulting to live.

The compatible scikit-learn 1.9.0 environment resolved the five version-pin
failures. The original 475/41 baseline and its 36/5 classification remain
preserved; the intermediate compatible rerun was 485 passed / 33 failed, and
the exact committed-code rerun was 486 passed / 33 failed, with only frozen
artifact/workload blockers remaining. See the report handoff index and frozen
artifact CSV for exact paths and expected hashes.

## Active continuation milestone control (2026-12-04)

**Canonical remaining engineering plan:** `docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md` (M0–M6). Current gate: **M0 complete; M1/M2 rootless engineering delivered, with isolated qualification/effectiveness still blocked or not validated**; M3 adaptation (RQ3 protocol still DEFERRED), M4 closed loop, M5 evaluation, M6 dashboard and laptop IoT demo remain ahead. See roadmap for exact exit criteria. This does not supersede frozen scientific gates.

**Current delivery target:** Linux laptop only; no Jetson deployment. Previously implemented isolated network-control drivers and observability are **not** equivalent to integrated autonomous defence or honeypot/adaptation functionality. Keep default execution non-enforcing. Verify branch and latest evidence before updating milestone status.


## Approved batched Codex delivery strategy (2026-12-04)

The binding execution order is **M0 closeout → Codex Shot 1 (M1 + M2) → Codex Shot 2 (M3 + M4) → final Codex shot (M5 + M6)**. This updates *engineering work batching*, not scientific RQs or research gates. Follow `docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md#binding-codex-execution-workflow-approved-2026-12-04` for objectives, scoped authorization, internal sequence and independent milestone exit criteria.

Every shot uses **Inspect → GSD Discuss → Plan → Execute → focused unit/contract tests → integration tests → separately authorized isolated live qualification → Verify → evidence freeze → Ship**. M1 and M2 must each be graded independently even when implemented in one prompt; same for M3/M4 and M5/M6. RQ3 remains deferred without protocol approval, and unvalidated detector decisions cannot activate uncontrolled enforcement. Shot 1 may ship rootless engineering while preserving its independent blocked/not-validated qualification gates.

## Codex Shot 1 M1 + M2 rootless increment (2026-12-04)

M0 evidence/report cleanup is complete at `e1ed1818603ab01fc36849750542eb4168e7e44a`.
Shot 1 added a fail-closed operational evaluation workflow, preserving the
18-feature model boundary and requiring disjoint train/validation/held-out
sessions. Missing or fixture-only evidence returns
`DETECTOR_EFFECTIVENESS_NOT_VALIDATED`; no threshold or frozen research result
was changed.

M1 result: `ROOTLESS_ENGINEERING_DELIVERED`, `TESTED_ROOTLESS`, but detector
effectiveness and genuine detector-triggered containment remain
`NOT_VALIDATED`; production execution is `NOT_AUTHORIZED`.

M2 result: `ROOTLESS_PROVIDER_DELIVERED`, `TESTED_ROOTLESS`. The loopback-only
SSH/Telnet/HTTP provider records bounded interaction digests in append-only
hashed JSONL evidence. Typed REDIRECT proposals default to `DRY_RUN` and
`NO_NETWORK_EFFECT`; isolated namespace qualification and real redirect remain
`BLOCKED`/`NOT_AUTHORIZED` pending a fresh action-specific authorization.

The combined rootless integration preserves separate detector/action and
deception evidence identities. No sudo, namespace mutation, live capture,
firewall operation, public honeypot exposure or protected-network redirect was
performed. See `docs/capstone/M1_AUTONOMOUS_DEFENCE_ACCEPTANCE.md`,
`M2_DECEPTION_ACCEPTANCE.md` and `M1_M2_INTEGRATION_REPORT.md`.

## M1 + M2 final gap-closure review (2026-12-04)

The rootless repair tightened deception lifecycle cleanup, bounded provider
configuration, external evidence-tamper detection and explicit approved
redirect CIDR/interface scope. Focused contract tests passed 11 tests; the
complete applicable M1/M2/action subset passed 102 tests. These are safety and
provenance improvements only. No independent held-out operational dataset,
detector-triggered kernel action, isolated honeypot, real REDIRECT or fresh
Stage-B authorization exists. The acceptance matrix is recorded in
`docs/capstone/M1_M2_GAP_CLOSURE_MATRIX.md`, and the draft approval package is
`docs/capstone/M1_M2_STAGE_B_AUTHORIZATION_TEMPLATE.md`.

M1 remains `ROOTLESS_ENGINEERING_DELIVERED`, effectiveness
`NOT_VALIDATED`, and genuine containment `NOT_AUTHORIZED`/`BLOCKED`. M2
remains `ROOTLESS_PROVIDER_DELIVERED`, isolated qualification `BLOCKED`, and
real REDIRECT `NOT_AUTHORIZED`. Do not begin M3/M4 from this result.

## Stage-B read-only preflight (2026-12-04)

At commit `705485f1d9ee89aef7fe53640201d864a40dd83c`, read-only host preflight
observed process namespace inode `4026531833`, but `/proc/1/ns/net` was not
readable by the ordinary account and unprivileged nftables inventory returned
`Operation not permitted`. No disposable namespaces or approved `ha-*` veths
exist. The candidate topology plan remains unexecuted. The current loopback
deception provider cannot receive traffic arriving on `ha-r0`; M2 requires a
namespace-local listener or a separately approved DNAT topology. The package is
`STAGE_A_PREPARED_NOT_APPROVED` with a proposed expiry and must be signed with an
external host identity before any privileged action.

## Stage-A package refresh (2026-12-04)

The Stage-A-only disposable namespace and passive ICMP package was refreshed
against reviewed implementation commit
`474be1a0773c613d8d742c699dbccb457cdbfa00`. The package is
`STAGE_A_PREPARED_NOT_APPROVED`; its proposed expiry is
`2026-12-04T04:45:19Z`. The owner-authorized read-only preflight independently
observed PID-1 and ordinary self namespace inode `4026531833`, a 176-entry
nftables baseline, no approved namespaces/interfaces, and host baseline digest
`85be6df1db76d1f96501fbe1a29afe6c89b9b1a825d9a4394f5a03543577ec14` (the
watchdog digest excludes only approved veth names while setup is in progress).
The package adds an exact fixed-argv topology procedure, post-creation identity
seal, 30-second bounded capture, independent `StageAWatchdog`, owned cleanup
and host-state comparison in
`docs/capstone/M1_M2_STAGE_A_PASSIVE_PROCEDURE.md`.

The ordinary-account `/proc/self/ns/net` observation was independently matched
to `/proc/1/ns/net` using the owner-authorized read-only check. No namespace,
interface, route, forwarding, firewall, capture socket or traffic generator
was executed. Stage-B enforcement and Stage-C deception/redirect remain out
of scope, and the historical M1/M2 gate statuses and evidence are unchanged.

## M1/M2 final Stage-B and Stage-C qualification (2026-12-04)

At reviewed commit `887a70472c8ad8d6355b9a6789a36009db4871a`, the owner-
authorized disposable action-layer run is sealed at
`/home/mishaz/HN-AISS-M1-STAGE-B-20261204-a74kdq6w`. Namespace-local BLOCK
measured 0% → 100% → 0% ICMP loss; RATE_LIMIT measured 0% baseline, 8%
bounded-flood loss and 638 tc drops, then recovered. Independent watchdogs
verified exact owned-object absence, post-cleanup namespaces were absent, and
the canonical host digest matched before/after/post-cleanup. This is
`M1_ACTION_LAYER_PASS` only: detector correlation is `NOT_OBSERVED`, detector
effectiveness and controller-crash recovery are `NOT_VALIDATED`, and the
production worker stayed inactive.

M2 Stage-C remains `BLOCKED`: the only provider binds loopback and the only
redirect executor is the explicit dry-run path, so no real listener, NAT,
traffic effect or rollback was executed. The complete gate record is
`docs/capstone/M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md`. B6-B2 remains
NO-GO and no M3/M4 work is entered.

## M2 Stage-C bounded qualification (2026-12-04)

The repaired namespace-local provider and owner-scoped DNAT backend were
qualified at implementation commit
`2756eb1302948b4527fd021100a3c748ddae3c15`. Evidence is sealed at
`/home/mishaz/HN-AISS-M2-STAGE-C-20261204-puzzl7cv`; manifest SHA-256 is
`7cebe9ce7b3e55cea8610414ecc4c4296726a524a0017ea271be599de12d3236`.
Direct and translated SSH/Telnet/HTTP traffic succeeded; manual rollback,
provider-stop failure handling, independent expiry and exact object absence
were observed. Seven interaction records were integrity-verified with
`UNKNOWN` ground truth. Host digest before/after matched and all namespaces
were removed.

Status: `M2_PASS_SCOPED_NAMESPACE_DECEPTION_DNAT`. REDIRECT remains
unimplemented for this cross-namespace topology; detector-triggered action,
detector effectiveness, public exposure, and M3/M4 remain gated.

## Codex Shot 2 — M3 + M4 (2026-12-04)

The M3 engineering barrier is implemented in `src/homenet_aiss/adaptation/`.
It records sealed evidence provenance, rejects UNKNOWN/ambiguous deception
records and held-out contamination, requires benign false-positive and
held-out guards, uses immutable candidate bytes, and persists audit/promotion/
rollback events. Its default status is `DEFERRED`; `TEST_ONLY_APPROVED` exists
only inside rootless contract tests. The frozen RQ3 adaptation contract remains
unchanged and no trusted-benign IF/AE model, threshold or policy was modified.

The M4 rootless nonadaptive closed loop is implemented in
`src/homenet_aiss/operational_v1/closed_loop.py`. It composes B5 metadata,
18-feature windows, genuine operational IF scoring, policy, the typed action
gateway, SQLite persistence, lifecycle recovery evidence and sealed deception
correlation. Duplicate actions, authorization rejection, rollback/expiry,
ledger tamper, restart and pending-action recovery are covered by rootless
tests. Read-only API/CLI status surfaces expose lifecycle and adaptation state.

Focused M3/M4 tests: 16 passed; broader operational/M1/M2 subset: 43 passed;
full repository run: 532 passed, 33 preserved governed frozen-artifact or
workload failures and 73 warnings with warnings enabled. The SQLite resource
leak and workload-generator file leak were fixed; remaining warnings are
joblib/NumPy and Starlette deprecations plus existing subprocess/file/database
cleanup warnings in historical service/worker tests. Evidence manifest:
`docs/capstone/M3_M4_ROOTLESS_EVIDENCE_20261204.json`.

Status: `M3_ENGINEERING_BARRIER_PASS_RQ3_DEFERRED` /
`M4_ROOTLESS_NONADAPTIVE_INTEGRATION_PASS`. Privileged detector-triggered
containment, adaptive promotion, M5 and M6 remain out of scope and unvalidated.

## Final M0–M4 backend integration acceptance (2026-12-04)

The final acceptance increment repaired `OperationalRuntime.stop()` so queue
sentinel insertion and worker join are deadline-bounded, concurrent stop callers
wait for the same finalized result, and worker/finalization errors propagate as
`FAILED` rather than a false successful shutdown. Three regression tests cover
concurrent idempotent stop, bounded queue backpressure and worker failure
recovery.

The focused M0–M4 gate passed 86 tests, including service/CLI/API/SQLite
restart, 18-feature operational inference, action boundaries, Stage-A/B/C
contracts, M3 governance, M4 lifecycle, and runtime shutdown tests. The exact
committed-code full suite collected 569 tests and completed with 536 passed,
33 failures and 32,084 warnings. All 33 failures remain the governed missing or
integrity-invalid research artifact/workload class; no artifacts were
regenerated and no assertions were weakened. The fresh log is preserved at
`evidence/final-observability/test-logs/HN-AISS-M0-M4-final-20261204.txt` and
passes the tracked SHA-256 inventory.

Decision: `PARTIAL_ACTIVE_BACKEND_PASS_WITH_LIMITATIONS`. M0 rootless backend,
M1/M2 scoped prior action-layer evidence, M3 engineering barrier and M4
rootless nonadaptive workflow pass their declared scopes. Detector
effectiveness, genuine detector-triggered containment, controller-death
containment, canonical B6-B2 inference, RQ3 adaptation, and production S8
remain NOT_VALIDATED/NO-GO/NOT_AUTHORIZED. M5/M6 were not started. See
`docs/capstone/M0_M4_FINAL_BACKEND_INTEGRATION_ACCEPTANCE.md`, the test matrix,
failure log and performance report.

## Final M0–M4 end-to-end hardening continuation (2026-12-04)

The lifecycle ledger now reconstructs sealed action receipts after controller
restart. `ClosedLoopController.dispatch()` consults that durable receipt before
calling an executor, preventing duplicate kernel submission for a reused action
ID. The restart-idempotency regression passes with the focused suite.

Final closeout documents are `M0_M4_END_TO_END_FINAL_ACCEPTANCE.md`,
`M0_M4_LIVE_INTEGRATION_EVIDENCE.md`, `M0_M4_FINAL_REGRESSION_MATRIX.md` and
`M0_M4_DEFECT_REPAIR_LOG.md`. The active result remains
`PARTIAL_ACTIVE_BACKEND_PASS`: all supported rootless backend behavior passes,
while genuine detector-triggered containment, controller-death recovery,
historical frozen inputs, RQ3 adaptation and production enforcement remain
separate blocked/not-validated gates. M5/M6 were not started.

The hardening rerun after durable receipt recovery passed 87 focused tests and
the exact full tree collected 570 tests with 537 passed, 33 governed failures
and 32,084 warnings. Its raw log is
`evidence/final-observability/test-logs/HN-AISS-M0-M4-final-hardening-20261204.txt`.

## Final live closed-loop qualification review (2026-12-04)

Read-only preflight confirmed passwordless sudo, no disposable namespaces and
unchanged host-only link/route/nftables digests. Source inspection established
that `ClosedLoopController` remains executor-injectable, but the operational
default is simulated and the only S8 adapter is fake-only; `s8_worker` requires
an independent root-owned approval/journal/watchdog boundary. No fresh
detector-triggered action-specific authorization or safe bridge exists in this
branch, so live closed-loop qualification is `BLOCKED`, not PASS. Prior
Stage-A/B/C evidence and the 1/3 controller-death observation remain separate
scoped/inconclusive records. M5/M6 were not started.

## S8 worker bridge implementation (2026-12-04)

`src/homenet_aiss/executor/s8_bridge.py` now provides an opt-in,
authenticated Unix-socket bridge with bounded frames, exact live provenance,
model/request digest binding, durable idempotency and pending-request recovery.
`s8_worker` exposes the corresponding optional listener only after its existing
root-owned approval, pinned receiver, topology and empty-ruleset checks pass.
The normal operational gateway remains simulated and the production worker is
inactive. Rootless bridge/worker-handler tests pass; no live bridge, namespace,
nftables rule or detector-triggered action was executed. Live M0–M4 remains
`BLOCKED` pending fresh action-specific approval and kernel qualification.

The post-bridge full-tree rerun at the final checkout collected 578 tests: 545
passed and 33 governed frozen-artifact/workload tests failed, with 32,084
warnings. The raw log is
`evidence/final-observability/test-logs/HN-AISS-S8-bridge-final-20261204.txt`
(SHA-256 `a8126221b0928a96ad2d3bf3cd60dddb8a11f743e1ada000a00eb0df571a6c85`).
No historical artifact or research assertion was regenerated or weakened.

## Final S8 live bridge qualification (2026-12-04)

The authenticated bridge was qualified in a fresh disposable source → gateway
→ receiver topology at commit `48109b79b22865c4a3ea4d277618313cef8b5890`.
Experiment `HN-AISS-S8-ACTION-20261204-ecc16223` bound the actual host and
receiver namespace identities, owner, exact ICMP scope, model/request digests,
worker identity, independent action watchdog, and a 30-second namespace lease.

The genuine B5/operational run supplied a real 18-feature window and IF score
`0.13032011728418125` below the frozen threshold, so policy selected `MONITOR`.
No detector-triggered action was fabricated or claimed. A separately authorized
action-layer request installed the exact receiver-owned nftables BLOCK, changed
the source probe from 3/3 replies to 0/3, rolled back through the independent
watchdog to `ACTION_ROLLED_BACK`/`OBJECT_ABSENCE_VERIFIED`, restored 3/3 replies,
and then let the namespace watchdog remove all claimed resources. Host before /
after state was equal. Immutable evidence is at
`/home/mishaz/HN-AISS-S8-ACTION-20261204-ecc16223` with manifest
`801c362e950702e64a00eeaaa79a25e1645069a58e1dad89b4b869651203ea07`.

Status: `S8_ACTION_LAYER_QUALIFIED_SCOPED; DETECTOR_TRIGGERED_CONTAINMENT_NOT_VALIDATED`.
Production enforcement remains inactive and unauthorized; canonical B6-B2 and
RQ3 decisions are unchanged; M5/M6 were not started.

## M5 reproducible systems measurements (2026-12-04)

Run `HN-AISS-M5-20261204-001` executed the versioned rootless M5 runner at
commit `17f09f3d9bf1481fba8ea1b5698db5cf1345b450` using five repetitions at
100, 500 and 1,000 synthetic `PacketMetadata` observations. The operational
18-feature artifact was loaded read-only with its sealed digest. The run
measured ingestion/extraction, IF cold/warm latency, policy/simulated receipt
and SQLite persistence, API TestClient latency, loopback-only deception, and
ledger restart recovery. Raw evidence is outside Git at
`/home/mishaz/HN-AISS-M5-20261204-001`; its manifest is
`53947268f369340112fa8cb6438001393774d2e0d696bd5f6a0b6da95c6287de`.

Decision: `M5_PASS_SCOPED_ROOTLESS_ENGINEERING`. Live namespace ingestion,
fresh S8/tc/DNAT timing, and independent detector effectiveness were not
evaluated in this rootless run; prior live/action evidence remains separate.
M6 and the teammate handoff were not started. See
`docs/capstone/m5/M5_FINAL_ACCEPTANCE.md` and the M5 experiment matrix.
The exact post-M5 full suite collected 581 tests: 548 passed and the same 33
governed failures; its raw log is
`evidence/final-observability/test-logs/HN-AISS-M5-full-suite-20261204.txt`.

## M5 live systems closeout (2026-12-04)

Read-only preflight at commit `259724f55c7e5b5cb86ff03f61d2255b8fd1ce13`
verified sudo availability, host namespace inode `4026531833`, boot ID
`ee997f7b-7b41-4e0d-b4cf-13f803168d90`, an empty approved namespace inventory,
and equal semantic host links/addresses/nftables plus byte-equal routes before
and after. Evidence is outside Git at
`/home/mishaz/HN-AISS-M5-LIVE-PREFLIGHT-20261204-c55e8bfb/` with manifest
`7557a53462071bd545b407cb1e6fd4b1176047f1a4cb34e47ab1a6062ae01771`.

No privileged mutation was performed because a fresh completed
action-specific approval record was not present. M5-L1 live capture is
`BLOCKED_PENDING_AUTHORIZATION`; fresh M5-L2 BLOCK, M5-L3 RATE_LIMIT and M5-L4
DNAT timing are `NOT_EVALUATED`; prior M5-L5 controller-death recovery remains
`INCONCLUSIVE`. Rootless M5 remains `PASS_SCOPED_ROOTLESS_ENGINEERING`; M6 was
not started.

## M5 live authorization package (2026-12-04)

Five separate pre-creation records were prepared for the current commit in
`docs/capstone/m5/authorization/` and indexed by
`docs/capstone/m5/M5_LIVE_AUTHORIZATION_PACKAGE.md`. Read-only facts are
populated; namespace/action identities, owner tokens, worker/watchdog runtime
identities, reviewer approval, and expiry are explicitly pending. No
privileged mutation is authorized until the relevant record is completed,
reviewed and sealed after resource creation.

## M5 one-shot execution increment (2026-12-04)

The operator's one-shot M5 instruction authorized the disposable passive L1
slice. It was executed from the reviewed clean worktree at commit
`a473beb26d8a82cbd850567562125c3baff4bbc9`, using a fresh independent
`StageAWatchdog` and the exact three-namespace/four-interface scope. Fifteen
sessions (low/medium/high offered ICMP intervals, five repetitions each)
delivered and durably persisted five packets per session with zero application
queue drops, parse errors, ordinal gaps, ICMP sequence gaps and kernel
`PACKET_STATISTICS` drops. All watchdog receipts were `CLEANED`, and semantic
host restoration was verified. L1 status is
`PASS_SCOPED_INGESTION; RESOURCE_PARTIAL` because RSS/file-descriptor telemetry
was not collected by the runner.

Evidence is outside Git at
`/home/mishaz/HN-AISS-M5-L1-20261204-a473beb-final-aggregate-230730/`, manifest
`590258a843eb6101c72838ceb0d5a68353829d5545b4af09521121c66df8afcf`; failed
attempts remain preserved under the matching `5d15edad`, `c84ff229` and
`a88522ad` directories. Fresh L2 BLOCK, L3 RATE_LIMIT, L4 DNAT and L5 crash
recovery remain `BLOCKED_PENDING_INDEPENDENT_REVIEW`; no action-layer mutation
was executed in this increment. Detector effectiveness, autonomous
containment and M6 remain unvalidated/not started. See
`docs/capstone/m5/M5_LIVE_EXECUTION_RECORD_20261204.md`.

## Final M5 report handoff (2026-12-05)

The final M5 handoff is
`docs/capstone/final-report/HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md`.
It consolidates the verified rootless M5-001 measurements and the sealed
M5-L1 live-ingestion slice without pooling them with prior action-layer or
scientific evidence. New tracked derived files are
`docs/capstone/m5/derived/live_l1_summary.csv`,
`live_l1_latency.svg` and `live_l1_integrity.svg`; all values are sourced from
the aggregate L1 summary and retain experiment/commit scope.

The authorization audit confirms that independent review is mandatory for
M5-L2 through M5-L5: the S8 bridge contract, Stage-B runbook and authorization
records require a genuine named reviewer, fresh exact-commit records, TTL,
watchdog, ownership and rollback verification. Passwordless sudo or operator
instructions do not replace that contract. The consolidated request remains in
`docs/capstone/m5/M5_L2_L5_INDEPENDENT_REVIEW_PACKET.md`; no reviewer approval
was fabricated and no L2–L5 privileged mutation was run.

Current M5 decision: `PARTIAL` — rootless engineering PASS_SCOPED and L1
`PASS_SCOPED_INGESTION; RESOURCE_PARTIAL`; L2–L5 blocked pending genuine
independent review; detector effectiveness and autonomous containment remain
`NOT_VALIDATED`; M6 is not started.
The dated governance resolution is
`docs/capstone/m5/M5_GOVERNANCE_DECISION_20261205.md`; owner authorization does
not replace the mandatory independent reviewer under the current S8 contract.

On 2026-12-05 the genuine independent approval in GitHub comment `7422370577`
by `JaspreetSingh33` was validated against the four immutable record hashes.
Fresh bounded runs were then executed with separate runtime seals and external
manifests. L2 BLOCK passed, L4 DNAT/deception passed, L5 controller-crash
recovery passed, and L3 RATE_LIMIT is inconclusive because the approved tc
flower/police filter was `not_in_hw` with zero counters and no traffic effect.
Results and evidence locations are recorded in
`docs/capstone/m5/M5_LIVE_EXECUTION_RECORD_20261205.md`. The original hashed
records were not edited. Detector-triggered containment remains
`NOT_VALIDATED`, production enforcement remains `NOT_AUTHORIZED`, and M6 was
not started.
