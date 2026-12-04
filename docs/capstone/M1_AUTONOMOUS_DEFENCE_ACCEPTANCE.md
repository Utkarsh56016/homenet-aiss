# M1 autonomous-defence acceptance — Shot 1

Date: 2026-12-04. Branch: `feat/issue16-operational-complete`. Current
review commit: `b1ffc88` (full SHA recorded after commit/push).

## Independent gate

**Decision: `BLOCKED` for qualification; `TESTED_ROOTLESS` for engineering.**

| Capability | Status | Evidence / limitation |
|---|---|---|
| 18-feature schema and model provenance | `IMPLEMENTED`, `TESTED_ROOTLESS` | Existing `OperationalDetector`, manifest and provenance tests |
| Train/validation/held-out evaluation workflow | `IMPLEMENTED`, `TESTED_ROOTLESS` | `evaluation_workflow.py`; split/session leakage checks; atomic report writer |
| Missing evidence handling | `IMPLEMENTED` | Returns `DETECTOR_EFFECTIVENESS_NOT_VALIDATED`; no fabricated metrics |
| Packet → score → policy proposal | `IMPLEMENTED`, `TESTED_ROOTLESS` | Existing pipeline plus M1/M2 integration test |
| Proposal → authorization → executor boundary | `IMPLEMENTED`, `TESTED_ROOTLESS` | `ActionGateway`, typed receipts and negative authorization tests |
| Kernel BLOCK/RATE_LIMIT from genuine detector output | `NOT_VALIDATED` | No fresh action-specific authorization; prior action-layer evidence is not detector-triggered evidence |
| Autonomous containment effectiveness | `NOT_VALIDATED` | No independent sealed operational held-out dataset |
| Production worker | `NOT_AUTHORIZED` | Remains inactive and outside FastAPI/detector process |

## Gap-closure update

The rootless review added explicit destination/interface scope to the REDIRECT
contract and fail-closed detection of tampered interaction logs before sealing.
These changes improve safety but do not create an independent held-out
operational dataset or authorize detector-triggered kernel execution. The full
matrix is in [`M1_M2_GAP_CLOSURE_MATRIX.md`](M1_M2_GAP_CLOSURE_MATRIX.md).

The evaluation workflow trains only on the declared benign train split, selects
the threshold from benign validation, and scores disjoint held-out sessions.
`FIXTURE_ONLY` or unavailable evidence produces an explicit negative gate.
No synthetic fixture result is presented as attack-detection effectiveness.

## Required next authorization

Before any M1 lab qualification, the operator must approve a fresh exact
namespace/interface/action scope, detector artifact and evidence manifest,
maximum TTL, independent watchdog, rollback command and host baseline. The
approval must explicitly state whether the detector is allowed to propose or
apply an action. Rootless tests do not satisfy that gate.
