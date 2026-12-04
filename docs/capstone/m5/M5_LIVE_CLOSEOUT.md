# M5 live systems benchmark closeout

## Scope and decision

This closeout is bound to commit
`a473beb26d8a82cbd850567562125c3baff4bbc9`. The required read-only host
preflight completed successfully, but no new namespace, capture, nftables, tc,
DNAT or watchdog mutation was performed: the repository requires a fresh,
action-specific approval record for each privileged experiment and no signed
record was present in the checkout. The result is **PARTIAL / READY FOR
OPERATOR AUTHORIZATION**, not a claim that the outstanding live groups passed.

Preflight evidence is outside Git at
`/home/mishaz/HN-AISS-M5-LIVE-PREFLIGHT-20261204-c55e8bfb/` with manifest
SHA-256 `7557a53462071bd545b407cb1e6fd4b1176047f1a4cb34e47ab1a6062ae01771`.

Observed values:

- ordinary and externally checked PID-1 network namespace inode: `4026531833`;
- boot ID: `ee997f7b-7b41-4e0d-b4cf-13f803168d90`;
- kernel: `7.3.6-arch1-1`, x86_64;
- iproute2 `7.3.0`, nftables `1.1.7`, tcpdump/libpcap `4.99.7/1.11.0`;
- approved namespace inventory before and after: empty;
- semantic host links, addresses and nftables digests: equal before/after;
- routes: byte-equal before/after.

The sealed M5-001 raw run remains unchanged and verifies at
`/home/mishaz/HN-AISS-M5-20261204-001/SHA256SUMS`.

## Live-group gate matrix

| Group | Decision | Evidence and limitation |
|---|---|---|
| M5-L1 live capture/ingestion | **BLOCKED_PENDING_AUTHORIZATION** | Preflight complete; no namespace or capture socket opened. Prior Stage-A evidence is separate. |
| M5-L2 BLOCK timing | **NOT_EVALUATED (fresh M5)** | Prior S8 action evidence is a separate qualification. |
| M5-L3 RATE_LIMIT | **NOT_EVALUATED (fresh M5)** | Prior Stage-B tc evidence is separate. |
| M5-L4 DNAT/deception timing | **NOT_EVALUATED (fresh M5)** | Prior M2 evidence proves bounded traffic effect only. |
| M5-L5 controller-crash recovery | **INCONCLUSIVE (prior evidence)** | Watchdog/journal cleanup mechanics passed, but the prior interval observed 1/3 replies. |

## Prior evidence retained as non-pooled references

The prior S8 journal recorded 207.883 ms from `QUEUED` to `INSTALLING`,
15.207 ms from `INSTALLING` to `ACTIVE`, and 7,913.937 ms from `ACTIVE` to
`OBJECT_ABSENCE_VERIFIED`. These are one prior action-layer run, not M5
repetitions and not detector-triggered evidence.

The prior Stage-B BLOCK effect was 3/3 → 0/3 → 3/3 ICMP replies. The prior
RATE_LIMIT effect was 0% baseline loss, 8% bounded-flood loss and 638 tc
drops/overlimits. The prior M2 run translated SSH, Telnet and HTTP sessions
through owner-scoped DNAT with `ground_truth=UNKNOWN`. These records remain in
their original evidence directories and are not combined with M5-001.

## Authorization package required before execution

The operator must complete a new record bound to the current commit and fresh
evidence directory. It must contain the actual boot ID and host namespace
inode above, exact disposable namespace/veth scope, action-specific owner and
TTL, executable/model hashes, worker and watchdog identities, host baseline
digest, rollback commands, expiry, and explicit operator/reviewer approval.
Post-creation seals must record actual namespace inodes, interface ifindexes
and MACs, routes, capture filter, socket/library capability, and evidence
manifest before any action request.

The permitted live commands are the reviewed `ip netns` topology plan,
receiver `ha-r0` capture with the ICMP-only filter
`ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20`, bounded
traffic generated only inside the disposable source namespace, and exact
owned-resource cleanup. BLOCK, RATE_LIMIT and DNAT each require separate
records; no production worker or host firewall writer is permitted.

Any identity, watchdog, counter, timestamp, receipt, cleanup or host-baseline
uncertainty is a stop condition. No live-source qualification or detector
effectiveness claim follows from this closeout.

The actionable five-record package is
[`M5_LIVE_AUTHORIZATION_PACKAGE.md`](M5_LIVE_AUTHORIZATION_PACKAGE.md).
