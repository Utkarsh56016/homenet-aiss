# HomeNet-AiSS — active autonomous-defence program

**As-of:** 2026-12-03 (Asia/Kolkata)
**Status:** Milestone A accepted for bounded *real isolated-lab monitoring*. Milestone B0 feasibility/data-contract review is **documentation-complete at `607d821f248fd562d8659de6e11391d6f7586db7`**. Independent review supports *rootless feature-only B1 implementation*, not scoring or deployment. Fully autonomous defence is **not** accepted.
**Implementation baseline:** `feat/autonomous-monitoring-a` at `8aa25e9e1983127581f88f1cc2ab8526122745d1`.
**Scope:** owned Linux x86_64 laptop / three isolated network namespaces. No Jetson hardware acceptance, real home-network authorization, or production host actuation implied.

## Start here

1. [Autonomous development roadmap](ROADMAP.md) — current A–G dependencies and acceptance gates.
2. [B0 review and B1 handoff](B0_REVIEW_AND_B1_HANDOFF.md) — actual B0 document review, rootless scope, review risks and next engineering acceptance criteria.
3. [Implementation, operator and research workflow](WORKFLOW.md) — GSD/Codex, safe concurrent changes, verification and evidence chain.
4. [Decisions, acceptance ledger and unresolved conflicts](DECISIONS_AND_GATES.md) — observed state versus proposal, research and actuation gates.
5. [Milestone A monitoring runbook](../capstone/MILESTONE_A_MONITORING_RUNBOOK.md) — exact bounded operator procedure; historical rootless status in the runbook is superseded for live-run acceptance by the evidence referenced below.
6. [Controlled laptop testbed roadmap](../capstone/LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md) and [hands-on protocol](../capstone/HANDS_ON_VALIDATION_PROTOCOL.md) — R0/R1/R2/R3 controls.
7. [S6–S8 critical path](../capstone/S6_S8_EXECUTION_CRITICAL_PATH_2026-12-02.md) and [S6-0 compatibility audit](../capstone/inspection/S6_0_ORACLE_PROVENANCE_REVIEW_2026-12-02.md) — canonical feature/inference limitations.
8. [GSD planning state](../../.planning/STATE.md) and [original GSD roadmap](../../.planning/ROADMAP.md) — historical phase records and research status; this directory is the **active engineering overlay**, not a replacement for scientific gates.

## Product goal and honest boundaries

The target system continuously observes an explicitly approved network, derives validated device/window features, evaluates a versioned anomaly detector, proposes proportionate responses, applies only authorized scoped actions, verifies/rolls back effects, and records all stages. Deception and candidate adaptation remain distinct, optional research workstreams.

The system today does **not** perform validated B5 -> frozen 115-feature IF/AE inference. A 100-feature pinned Kitsune reference is not equivalent to the 115-feature UCI N-BaIoT training schema, and the 2018 generator's precise semantics remain unresolved. No automatically triggered production containment is authorized.

## Latest operator-reported acceptance

| Lane | Status | Evidence and interpretation |
| --- | --- | --- |
| S9 frozen offline demonstrator | BOUNDED TERMINAL ACCEPTED | Operator reported 54-file SHA-256 verification at `~/HN-AISS-P3-S9-nkqS3GO9`; actual frozen IF/AE scoring on approved fixture, SQLite, read-only capture display; simulated actions only. Original screenshot runbook condition intentionally not met. |
| A — continuous passive lab observation | BOUNDED REAL-CAPTURE ACCEPTED | Operator reported 23 finalized sessions, 12 real ICMP packet observations (6 per direction), zero reported parser/queue drops/session failures, 20 minutes service uptime, clean stop and restart preserving 21 original sessions, 69 evidence files with passing SHA-256 manifest at `~/HN-AISS-MILESTONE-A-LIVE-e8S0vGhQ`. |
| Disposable kernel rule qualification | ACCEPTED, INDEPENDENT LAB MECHANISM | R3-2C 3/0/3 probe in disposable namespace at separate commit `fcafbae93c71e868f65553329e7c9fc6c5f6f1f4`. Does not authorize production worker or ML-triggered enforcement. |
| B0 — new detector feasibility | B0 DOCUMENTATION COMPLETE / ENGINEERING REVIEWED | [B0 commit](https://github.com/Utkarsh56016/homenet-aiss/commit/607d821f248fd562d8659de6e11391d6f7586db7) proposes `B_DEVICE_WINDOW_V1` and B1 rootless-only work; no training, operational source acceptance or research authorization. |
| B1–B3 — feature, candidate model and shadow inference | NOT ACCEPTED | B1 rootless feature-only implementation next; B2 training/collection and B3 scoring remain separately gated. |
| C/D — autonomous response / enforcement | NOT ACCEPTED | Live policy may later issue shadow proposals; production executor inactive and `NOT_AUTHORIZED`. |
| E/F — deception/adaptation | NOT ACCEPTED / DEFERRED | RQ3 remains deferred; honeypot-derived malicious evidence must not be ingested as trusted benign training. |

**Evidence location:** Operator-local directories are outside Git and are not accessible to a fresh clone. Summaries here are operator-reported and code-reviewed where specified, not independently re-executed by this documentation change. Never commit private host network inventories, raw PCAPs, frozen models, secrets or altered experiment results.

## Before doing work

Read `AGENTS.md`, `WORKFLOW.md`, `DECISIONS_AND_GATES.md`, `.planning/STATE.md` and the latest task-specific runbook. Work only on a fresh scoped branch/worktree. Resolve source conflicts explicitly. A reviewable engineering PR is not a research authorization.
