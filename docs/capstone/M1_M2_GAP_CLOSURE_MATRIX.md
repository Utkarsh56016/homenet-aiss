# M1 + M2 gap-closure matrix — 2026-12-04

This matrix records the final rootless engineering review and the blockers
that require a separate operator authorization or research evidence package.
It is not a live qualification record.

| Gap ID | Expected behavior | Observed behavior | Correction / decision | Test or evidence | Gate |
|---|---|---|---|---|---|
| M1-01 | Packet metadata produces an 18-feature vector and genuine IF score | Operational pipeline extracts complete windows and records model score/provenance | Retained existing pipeline; added explicit fail-closed evaluation workflow | `tests/test_m1_m2_integration.py`, `tests/test_operational_evaluation_workflow.py` | TESTED_ROOTLESS |
| M1-02 | Held-out effectiveness is independently measurable | No independently sealed benign and suspicious operational sessions are available | Do not tune, synthesize or claim effectiveness; workflow returns `DETECTOR_EFFECTIVENESS_NOT_VALIDATED` | Evaluation workflow negative gate | NOT_VALIDATED |
| M1-03 | Detector proposal is separated from kernel actuation | Default gateway is `SIMULATED_OFFLINE`; production worker is inactive | Preserve typed action boundary and require an exact authorization reference for `LAB_EXECUTE` | `tests/test_operational_actions.py`, `tests/test_network_actions.py` | NOT_AUTHORIZED |
| M1-04 | Authorized action has ownership, TTL, rollback and recovery | S8 action-layer fake/real-driver tests exist, but no fresh action-specific approval exists for this run | Do not execute; use existing reviewed S8 worker only after a new approval and post-creation identity seal | Existing S8/R3 evidence and runbook | BLOCKED |
| M1-05 | End-to-end genuine detector-triggered containment is demonstrated | No authorized detector-triggered kernel experiment was run | Keep detector-triggered containment unvalidated; separately label action-layer evidence | M1 acceptance report | NOT_VALIDATED |
| M2-01 | Bounded SSH/Telnet-like and HTTP deception services | Loopback provider starts/stops, records sessions and bounded payload digests; no command execution | Hardened startup cleanup, bounded session/payload configuration and stop failure reporting | `tests/test_deception.py`, `tests/test_m1_m2_integration.py` | TESTED_ROOTLESS |
| M2-02 | Evidence survives restart and detects tampering | JSONL is fsynced and idempotent; external mutation is now detected before sealing | Fail closed when integrity is not `VERIFIED` | `test_evidence_seal_fails_closed_after_tampering` | TESTED_ROOTLESS |
| M2-03 | Redirect target is explicit and isolated | Prior contract accepted a non-protected address without an explicit approved destination scope | Added `approved_redirect_cidrs` and `redirect_interfaces`; default scope is empty and rejects real targets | Redirect scope negative tests | TESTED_ROOTLESS |
| M2-04 | Isolated honeypot has no protected-network or Internet reachability | Only loopback rehearsal exists; no disposable namespace qualification | Prepare, but do not execute, the two-stage approval package | `M1_M2_STAGE_B_AUTHORIZATION_TEMPLATE.md` | BLOCKED |
| M2-05 | Real REDIRECT has verified traffic effect and rollback | No namespace-local NAT/redirect executor was authorized or run | Keep typed gateway dry-run only; implementation must be reviewed against the approved namespace topology before enabling | Official nftables semantics and runbook | NOT_AUTHORIZED |
| M2-06 | Honeypot receives traffic on the approved packet path | Read-only preflight confirmed the current provider binds only `127.0.0.1`; it cannot receive `ha-r0` traffic for `10.250.42.20` | Require a namespace-local listener or a separately approved DNAT topology; do not call loopback rehearsal isolated | `M1_M2_STAGE_B_READ_ONLY_PREFLIGHT.md` | BLOCKED |
| SB-01 | Pre-creation approval binds actual host and tool identity | Self inode and tool versions are observed, but `/proc/1/ns/net` and unprivileged host nftables inventory are unavailable | Leave package `STAGE_A_PREPARED_NOT_APPROVED`; operator must supply external host identity and sign exact Stage-A scope/expiry | Read-only preflight record, Stage-A procedure and authorization template | BLOCKED |
| M1M2-01 | Complete qualification record is reproducible | Rootless tests and historical evidence are reproducible; live identity/effect evidence is absent | Ship rootless engineering only and request specific approval for Stage B | Full focused suite and evidence index | BLOCKED |

## Acceptance summary

- `M1_ROOTLESS_ENGINEERING`: `PASS`
- `M1_DETECTOR_EFFECTIVENESS`: `NOT_VALIDATED`
- `M1_GENUINE_DETECTOR_TO_POLICY`: `TESTED_ROOTLESS`
- `M1_AUTHORIZED_EXECUTOR`: `NOT_AUTHORIZED`
- `M1_KERNEL_TRAFFIC_EFFECT`: `BLOCKED`
- `M1_WATCHDOG_RECOVERY`: `BLOCKED` for this new run; prior action-layer evidence is not detector-triggered evidence
- `M1_END_TO_END_QUALIFICATION`: `BLOCKED`
- `M2_ROOTLESS_PROVIDER`: `PASS`
- `M2_ISOLATED_HONEYPOT`: `BLOCKED`
- `M2_SESSION_EVIDENCE`: `TESTED_ROOTLESS`
- `M2_PROTECTED_NETWORK_ISOLATION`: `BLOCKED`
- `M2_AUTHORIZED_REDIRECT`: `NOT_AUTHORIZED`
- `M2_TRAFFIC_EFFECT_AND_CORRELATION`: `BLOCKED`
- `M2_ROLLBACK_AND_RECOVERY`: `BLOCKED` for real redirect
- `M2_END_TO_END_QUALIFICATION`: `BLOCKED`
