# M5-L2 through M5-L5 independent-review packet

## Review status

`BLOCKED_PENDING_GENUINE_INDEPENDENT_REVIEW`

Prepared from branch `feat/issue16-operational-complete` at reviewed source
`452652be0198ebd0e68eff3ba0c4a1929906d8df`. The records below are fresh,
unapproved pre-creation packages and are not an execution approval. No
privileged L2, L3, L4 or L5 operation was executed in this increment.

The prior records and evidence are preserved exactly as authored. The refreshed
records bind the current reviewed source and use new evidence roots; their
approval fields remain `approved: false` and `PENDING_INDEPENDENT_REVIEWER`.

## Records presented for review

| Group | Record | SHA-256 | Scope | TTL | Evidence root |
|---|---|---|---|---:|---|
| M5-L2 | [`M5-L2-block.json`](authorization/M5-L2-block.json) | `1f8d8c3de4f3be7efba3fe9325039bfb7a3afb40f144fdbf568fc8176ed18f6a` | Authenticated namespace-local ICMP BLOCK, `10.250.42.10 → 10.250.42.20`, `ha-r0` | 10 s | `/home/mishaz/HN-AISS-M5-L2-20261205-452652b` |
| M5-L3 | [`M5-L3-rate-limit.json`](authorization/M5-L3-rate-limit.json) | `7989cece9ffef8ee29d4eb545d15fc027bcd9883023734e376f31ead99db215d` | Namespace-local tc RATE_LIMIT on `ha-r0`, 16 kbit/s bounded ICMP lab traffic | 30 s | `/home/mishaz/HN-AISS-M5-L3-20261205-452652b` |
| M5-L4 | [`M5-L4-dnat-deception.json`](authorization/M5-L4-dnat-deception.json) | `7e61e2d6a81fcda8f051ac5cfd9e27ab28bcb584d1caee28a99f5119b585bb0b` | Gateway-local owner-scoped DNAT to receiver `10.250.42.20`, ports 22/23/80 | 30 s | `/home/mishaz/HN-AISS-M5-L4-20261205-452652b` |
| M5-L5 | [`M5-L5-controller-crash.json`](authorization/M5-L5-controller-crash.json) | `065b0943ada47e73fed17a9a1c7988f2796f1184d1b0643705777f8941042a87` | Namespace-local ICMP BLOCK followed by controller `SIGKILL` after active read-back | 10 s | `/home/mishaz/HN-AISS-M5-L5-20261205-452652b` |

The refreshed authorization-record index is sealed in
`docs/capstone/m5/authorization/SHA256SUMS` after this commit; it is still an
unapproved package and is not evidence of execution.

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
