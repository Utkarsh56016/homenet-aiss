# Phase 0 Approval Packet

**Record ID:** `phase0-approval-00`
**Task Scope:** Plan 00-06 Task 1 literature-lock tracer only
**Current Gate Status:** pending
**Decision Option:** pending human review
**Decision Authority:** Human scientific reviewer during Plan 00-06 approval gate

This packet currently contains the canonical literature-lock tracer plus the skeleton for the later full Phase 0 approval packet. It is not full Phase 0 approval.

Engineering acceptance does not imply research-gate approval, hypothesis support, publication evidence, scientific validation, or paper claim validity. A validator PASS means only that the artifact conforms to structural and semantic checks.

## Evidence Links

The literature gate approval, if later granted, applies to exact artifact versions and SHA-256 hashes, not to mutable filenames.

| Artifact | SHA-256 | Role | Status |
|---|---|---|---|
| `research/literature/literature-matrix.md` | `2f91d380c591e601b0a085452ffd72e81d369089f61a4dff0ee32875c385498e` | Bounded literature matrix and gap-chain evidence | Plan 00-02 literature-ready; gate pending |
| `research/literature/search-log.md` | `edb11f3cb529c45e241fb100dee756abb30826c0ffa4fca21da163ab28d90096` | Canonical literature search log | Plan 00-02 literature-ready; canonical repository path |
| `research/literature/nearest-work-dossier.md` | `58f1f8ff270141f31a019a1bbfca685471e5a1454843d5685a9add6c25dc81ee` | Nearest-work, comparator, novelty-threat, contradiction, overlap, and uncertainty dossier | Plan 00-02 literature-ready; gate pending |
| `research/position/research-position.md` | `214b5d7d7012f1d5de38d0370674f702822f078e4ce963058220786809bd13ee` | Provisional research-position dossier | RQs, hypotheses, and contributions remain provisional |
| `research/gates/literature-lock.json` | `a9272c852e62c24ad5410db149940e4c44dace7feae2842570bcc8e79f1d2e25` | Literature-lock source record with D-03 predicates | `literature_readiness_status: ready_to_close_00_02`; `research_gate_status: pending` |

Path note: the repository canonical search-log path is `research/literature/search-log.md`; no `research/literature/literature-search-log.md` artifact is created by this task.

## Gate References

| Gate ID | Source Record | Gate Status | Research Gate Status | Hypothesis Outcome | Decision Authority |
|---|---|---|---|---|---|
| `LIT-GATE-00` | `research/gates/literature-lock.json` / `literature-lock-00` | pending | pending | not_evaluated | Human scientific reviewer during Plan 00-06 approval gate |

The gate register for this task is `research/gates/gate-register.json`. It contains one complete literature gate entry only. Other Phase 0 gates remain pending and are not populated or approved by Task 1.

## Status Separation

- `engineering_acceptance_status: pending`
- `research_gate_status: pending`
- `hypothesis_outcome: not_evaluated`
- `gate_status: pending`

Engineering acceptance does not imply research-gate approval. Research-gate approval does not imply hypothesis support. Hypothesis outcome requires experiment evidence, and no publication-grade experiments have run in Phase 0.

## Hash Freeze Semantics

Approval equals approval of exact artifact versions and hashes.

Approval does not mean approval of future bytes at the same path. If a governed artifact changes after approval, the old approval does not silently apply to the new content.

The current Task 1 literature snapshot uses SHA-256 over current repository file bytes, recorded in lowercase hexadecimal in `research/gates/gate-register.json` and in the evidence table above.

## D-16 Change Control

After approval, a scientific-contract change requires:

- new artifact version
- new SHA-256
- rationale
- change description
- methodology impact assessment
- implementation impact assessment
- experiment impact assessment
- paper-claim impact assessment
- affected gate IDs
- re-review decision

Silent in-place methodology edits after freeze are prohibited. Engineering-only changes that genuinely do not affect a frozen scientific contract may be handled separately only when the distinction and non-impact rationale are explicit.

## D-03 Literature Predicates

| Predicate ID | Requirement | Status | Evidence Refs | Blockers | Residual Uncertainty | Downstream Effect |
|---|---|---|---|---|---|---|
| `D03-FREEZE-01` | nearest prior work is identifiable | ready for human review, not approved | `NW-0002`..`NW-0014` | none | none assigned to this predicate | Approval lets later review rely on the nearest-work map; it does not approve methodology or hypotheses. |
| `D03-FREEZE-02` | major novelty threats documented | ready for human review, not approved | `NT-0001`..`NT-0006`, `NT-0009`..`NT-0024` | none | none assigned to this predicate | Approval lets narrowed claims be reviewed against documented novelty threats; broad component novelty remains retired. |
| `D03-FREEZE-03` | each retained research direction has literature motivation | ready for human review, not approved | `RQ1`, `RQ2`, `RQ3`, `C-SECONDARY-3` | none | `RU-0019` for RQ3 disposition approval | Retained directions remain literature-motivated and provisional; RQ3 disposition remains separate. |
| `D03-FREEZE-04` | each contribution candidate has a meaningful comparator | ready for human review, not approved | `COMP-0001`..`COMP-0034` | none | none assigned to this predicate | Exact comparator implementations remain later contract work. |
| `D03-FREEZE-05` | claimed gaps are evidence-backed | ready for human review, not approved | `GAP-0002`, `GAP-0003`, `GAP-0004`, `GAP-0005` | none | none assigned to this predicate | Gap chains may support final Phase 0 wording only after human approval; they do not prove hypotheses. |
| `D03-FREEZE-06` | contradictions or overlapping prior work reconciled | ready for human review, not approved | `CONTRA-0001`..`CONTRA-0004`, `OVERLAP-0001`..`OVERLAP-0016` | none | none assigned to this predicate | Overlap and contradiction records constrain final wording; invalidated broad novelty claims remain blocked. |
| `D03-FREEZE-07` | remaining literature uncertainty unlikely to materially change RQs or experiment design | ready for human review, not approved | `RU-0001`..`RU-0019` | none | all `RU-0001`..`RU-0019`, classified non-blocking by the source record | Residual uncertainties are accepted only as routed limitations or downstream contract work if approved. |

## D-04 No Forced Freeze

The source literature gate preserves D-04: insufficient evidence keeps the relevant RQ or contribution provisional rather than forcing a freeze.

Current research-position status:

| Item | Status |
|---|---|
| `RQ1` | provisional |
| `RQ2` | provisional |
| `RQ3` | provisional |
| `H1` | provisional; outcome not_evaluated |
| `H2` | provisional; outcome not_evaluated |
| `H3` | provisional; outcome not_evaluated |
| `C-PRIMARY` | provisional |
| `C-SECONDARY-1` | provisional |
| `C-SECONDARY-2` | provisional |
| `C-SECONDARY-3` | provisional |

RQ1 is framed as an empirical detector/resource comparison, not standalone detector-method novelty. RQ2 is narrowed around contextual plus detector-reliability/model-agreement evaluation under constrained home-IoT conditions. RQ3 broad honeypot/adaptation/continual-learning novelty is retired, and Plan 00-05 proposes deferral.

## Blockers

Literature-lock blockers for this Task 1 tracer: none recorded in `research/gates/literature-lock.json` after Plan 00-02 final synthesis.

This zero-blocker statement applies only to the literature-lock gate. It does not approve or clear blockers in experiment, final-test, evaluation, safety, or RQ3 gates.

## Residual Uncertainties

The literature source record keeps `RU-0001` through `RU-0019` as non-blocking residual uncertainties after final synthesis. They are routed to downstream contracts, later experiments, paper limitations/future work, or Plan 00-05/00-06 RQ3 disposition review.

Key visible examples:

- `RU-0002`: exact RQ1 baselines/resources/datasets/features belong to the experiment contract.
- `RU-0009`: device-specific vulnerability attribution must remain constrained.
- `RU-0014`: held-out attack variant/family or temporal-future unit belongs to data/split contracts.
- `RU-0019`: RQ3 survival/defer decision belongs to Plan 00-05 proposal and Plan 00-06 approval.

## Proposed Decision Field

Task 1 does not select a final decision.

Reserved final Plan 00-06 outcomes:

1. `APPROVE_LOCKS_PLUS_RQ3_SURVIVES`
2. `APPROVE_LOCKS_PLUS_RQ3_DEFERRED`
3. `REQUEST_REVISIONS`

Given Plan 00-05, RQ3 deferred is the current proposal, but final selection belongs to the later Plan 00-06 human approval step.

## Does Not Unlock

This Task 1 tracer does not unlock:

- hypothesis support
- publication-grade experiment claims
- dataset, split, feature, model, threshold, or policy freeze
- live capture, live network action, deception, or adaptation implementation
- Phase 1 start
- unrestricted methodology edits

## Task 1 Status

Task 1 prepares evidence for later human decision. It does not approve the literature gate or full Phase 0.
