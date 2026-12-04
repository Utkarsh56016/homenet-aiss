# M5-L2 through M5-L5 independent-review packet

## Review status

`BLOCKED_PENDING_GENUINE_INDEPENDENT_REVIEW`

Prepared from branch `feat/issue16-operational-complete` at the documentation
tip inspected for this handoff, `7aded2b`. The final handoff commit is not an
execution approval and must be rebound before a future run. No privileged L2, L3, L4 or L5
operation was executed in this increment.

The four existing records are preserved exactly as authored. They bind the
reviewed implementation baseline
`a473beb26d8a82cbd850567562125c3baff4bbc9`, not the current documentation tip,
and therefore must be regenerated/reviewed against the exact execution commit
before approval. Their current approval fields are all `approved: false` and
`PENDING_INDEPENDENT_REVIEWER`.

## Records presented for review

| Group | Record | SHA-256 | Scope | TTL | Evidence root |
|---|---|---|---|---:|---|
| M5-L2 | [`M5-L2-block.json`](authorization/M5-L2-block.json) | `f0e453b79a6bc0083e3d59420abfdd22bdafea1268808696b01ba1f0870b8f80` | Authenticated namespace-local ICMP BLOCK, `10.250.42.10 → 10.250.42.20`, `ha-r0` | 10 s | `/home/mishaz/HN-AISS-M5-L2-20261204-a473beb` |
| M5-L3 | [`M5-L3-rate-limit.json`](authorization/M5-L3-rate-limit.json) | `4b392791ccdb8899e4232bef364de047cc59cf2234187d5544b6426c3648c90b` | Namespace-local tc RATE_LIMIT on `ha-r0`, 16 kbit/s bounded ICMP lab traffic | 30 s | `/home/mishaz/HN-AISS-M5-L3-20261204-a473beb` |
| M5-L4 | [`M5-L4-dnat-deception.json`](authorization/M5-L4-dnat-deception.json) | `a2eebf6b7a66ecd9d1b70d81c4de26bfb26a438a149089d92d5e5a56060d4d29` | Gateway-local owner-scoped DNAT to receiver `10.250.42.20`, ports 22/23/80 | 30 s | `/home/mishaz/HN-AISS-M5-L4-20261204-a473beb` |
| M5-L5 | [`M5-L5-controller-crash.json`](authorization/M5-L5-controller-crash.json) | `83a162740c1e209b1c3c4f351fafd45167f3414b15a04371043c9820ae3f035c` | Namespace-local ICMP BLOCK followed by controller `SIGKILL` after active read-back | 10 s | `/home/mishaz/HN-AISS-M5-L5-20261204-a473beb` |

The existing authorization-record index manifest is
`f5be720c06e7fc6fff1bde06cdbabc2bb8bcc9bedbec946b477ddfe56f0606be`.

## Common safety contract

The only permitted resources are `hn-aiss-source`, `hn-aiss-gateway`,
`hn-aiss-receiver` and `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0` on the private
`10.250.42.0/29`, `10.250.42.8/29`, and `10.250.42.16/29` segments. Host
firewall, physical interfaces, Wi-Fi, WARP/VPN, DNS, Docker, default routes,
public targets and production workers are prohibited.

Each reviewer approval must bind the exact source commit, fresh evidence path,
boot ID, host namespace identity, executable/model hashes, unique action owner
and ID, post-creation namespace/interface seals, worker and watchdog identity,
absolute expiry, rollback commands, and stop conditions. Approval must be
recorded by the genuine designated reviewer; operator authorization alone does
not satisfy this gate.

## Why this review is mandatory

This is a contract gate, not a workflow preference. The S8 bridge template
requires an independent reviewer field and a signed action-specific record;
`S8_WORKER_BRIDGE_CONTRACT.md` requires a fresh approval containing the exact
namespace identities, action scope, expiry, watchdog and rollback evidence;
the Stage-B runbook requires separate approvals for BLOCK and RATE_LIMIT; and
the M5 records encode `PENDING_INDEPENDENT_REVIEWER` with `approved: false`.
The implementation therefore rejects an unreviewed or stale record even when
the operating-system account has passwordless sudo. The reviewer must be a
genuine separate person or the project's established independent review
mechanism, not the operator or this chat.

## Consolidated approval request

Before any privileged mutation, regenerate all four JSON records against the
final reviewed source commit, assign fresh evidence directories and absolute
expiry values, fill actual post-creation identities, and obtain both operator
and independent-reviewer approval. The reviewer should sign each record and
the index after checking the exact scope, TTL, watchdog readiness, ownership
read-back, rollback commands and host-state comparator. The records listed
above remain preserved reference material; they are not current authorization.

The dated governance resolution is
[`M5_GOVERNANCE_DECISION_20261205.md`](M5_GOVERNANCE_DECISION_20261205.md):
the owner’s authorization does not replace the mandatory independent reviewer
under the current S8 security contract.

## Reviewer checklist

- [ ] Current-HEAD records regenerated and SHA-256 sealed.
- [ ] Independent reviewer identity and approval timestamp recorded.
- [ ] Operator approval and expiry recorded.
- [ ] Fresh evidence directory per group assigned.
- [ ] Watchdog armed and durable readiness observed before mutation.
- [ ] Namespace/interface ownership and receiver ruleset baseline sealed.
- [ ] Exact action object ownership and rollback read-back defined.
- [ ] Host before/after snapshots and semantic comparator defined.
- [ ] Resource limits and bounded traffic procedure reviewed.
- [ ] Failure-stop conditions accepted.

Until every applicable box is genuinely satisfied, the decisions remain:

| Group | Decision |
|---|---|
| M5-L2 | `BLOCKED_PENDING_INDEPENDENT_REVIEW` |
| M5-L3 | `BLOCKED_PENDING_INDEPENDENT_REVIEW` |
| M5-L4 | `BLOCKED_PENDING_INDEPENDENT_REVIEW` |
| M5-L5 | `BLOCKED_PENDING_INDEPENDENT_REVIEW` |

No M5-L2 through M5-L5 results, PASS claims, timing samples or action receipts
may be generated from the prior L1 evidence or historical S8/M1/M2 runs.
