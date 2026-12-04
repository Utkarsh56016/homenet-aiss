# M2 deception acceptance — Shot 1

Date: 2026-12-04. Branch: `feat/issue16-operational-complete`. Current
review commit: `b1ffc88` (full SHA recorded after commit/push).

## Independent gate

**Decision: `TESTED_ROOTLESS`; `QUALIFIED_IN_ISOLATED_LAB` is `BLOCKED`.**

| Capability | Status | Evidence / limitation |
|---|---|---|
| Replaceable provider interface | `IMPLEMENTED`, `TESTED_ROOTLESS` | `DeceptionProvider` and `LoopbackDeceptionProvider` |
| SSH-like/Telnet-like bounded listeners | `IMPLEMENTED`, `TESTED_ROOTLESS` | Loopback banner-only handlers; no command execution |
| HTTP smart-device emulator | `IMPLEMENTED`, `TESTED_ROOTLESS` | Fixed loopback HTTP response |
| Session and interaction identity | `IMPLEMENTED`, `TESTED_ROOTLESS` | Session IDs, timestamps, source identity, payload digest |
| Evidence durability/integrity | `IMPLEMENTED`, `TESTED_ROOTLESS` | Append-only JSONL, idempotency, SHA-256 sealing and restart test |
| Ground-truth discipline | `IMPLEMENTED` | Default `UNKNOWN`; ambiguous interactions require a reason |
| Isolation proof in a disposable namespace | `BLOCKED` | Requires fresh privileged topology and post-creation identity seal |
| Real REDIRECT | `NOT_AUTHORIZED` | Typed `RedirectProposal` and dry-run gateway only |
| Protected-network reachability proof | `BLOCKED` | No privileged or live network operation performed |

Honeypot interactions are evidence, not automatic malicious labels, and are
not used for trusted-benign detector retraining. The loopback provider is a
rootless engineering rehearsal and must not be described as an isolated
honeypot qualification.

## Gap-closure update

Provider startup cleanup, bounded session/payload configuration, stop deadline
reporting, evidence tamper detection and explicit approved redirect CIDRs are
now covered by rootless tests. Namespace isolation, protected-network egress
proof, real REDIRECT traffic effect and rollback remain blocked pending the
signed Stage-B package in [`M1_M2_STAGE_B_AUTHORIZATION_TEMPLATE.md`](M1_M2_STAGE_B_AUTHORIZATION_TEMPLATE.md).
