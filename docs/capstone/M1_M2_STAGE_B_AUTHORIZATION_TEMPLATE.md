# M1 + M2 Stage-B authorization template

**Status: `PREPARED_NOT_APPROVED`.** This is an operator-review package, not
permission to run `sudo`, create namespaces, capture packets, install nftables
rules or redirect traffic. The current Codex increment did not execute any
privileged operation.

Read-only preflight completed at `2026-12-04T03:48:16Z` and is recorded in
[`M1_M2_STAGE_B_READ_ONLY_PREFLIGHT.md`](M1_M2_STAGE_B_READ_ONLY_PREFLIGHT.md)
and the ignored local summary under
`evidence/final-observability/stage-b/M1-M2-PREFLIGHT-20261204/`.

## Pre-creation approval

The operator must fill and sign every value below before resource creation.

| Field | Required value |
|---|---|
| Qualification source commit (preflight) | `8417dc14b3ec1dbdb7df53603f093d744a71a36a` |
| Host identity | Self namespace inode observed as `4026531833`; `/proc/1/ns/net` returned `Permission denied`; externally established initial-host inode remains `UNKNOWN` and must be supplied after approval |
| Namespaces | `hn-aiss-source`, `hn-aiss-gateway`, `hn-aiss-receiver` only |
| Veths | `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0` only |
| Address segments | `10.250.42.0/29`, `10.250.42.8/29`, `10.250.42.16/29` only |
| Endpoints | source `10.250.42.10`, gateway `10.250.42.9`/`10.250.42.17`, receiver `10.250.42.20` |
| Capture scope | Receiver `ha-r0`; ICMP-only filter `ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20` |
| Permitted actions | **Stage A proposal:** create/read/rollback only the three disposable namespaces and four veths, passive ICMP observation, and no enforcement. **Stage B proposal:** separate approval required for BLOCK/RATE_LIMIT. **M2 redirect:** not in this approval until a deception namespace/listener and NAT path are specified |
| Maximum duration | 30 seconds, with action TTL no greater than the approved value and no more than 30 seconds |
| Watchdog | Independent process identity, readiness proof, deadline and emergency stop path |
| Evidence root | Proposed fresh directory `~/HN-AISS-M1-M2-STAGE-B-20261204-<unique>`; never reuse sealed Stage-A/Stage-B evidence |
| Host baseline | Read-only links, routes, addresses, ruleset, firewall and process snapshots |
| Stop conditions | Any identity, ownership, route, filter, watchdog, journal, timeout or cleanup uncertainty |
| Proposed approval expiry | `2026-12-04T04:03:16Z` (15 minutes after this preflight); regenerate if approval occurs later |
| Approval | Named operator, reviewer, approval timestamp and expiry are still **PENDING** |

The host read-only inventory also observed `/usr/bin/ip` (iproute2 7.3.0),
`/usr/bin/nft` (1.1.7) and `/usr/bin/tcpdump` (4.99.7/libpcap 1.11.0), but the
unprivileged nftables inventory returned `Operation not permitted`. These are
candidate tool identities, not an approved baseline.

The final package revision is documentation-only relative to the qualification
source commit above. The operator must regenerate and re-sign the package if
the source or current HEAD changes before approval.

## Post-creation identity seal

Before any listener, capture socket, NAT/redirect or enforcement action, record
actual values rather than copying the plan:

- namespace inodes and retained descriptor identities;
- veth ifindexes, names, MACs and owning namespace;
- exact IPv4 addresses and routes in every namespace;
- empty receiver ruleset and host firewall snapshot;
- executable and loaded-library hashes for capture, provider and watchdog;
- exact BPF filter, socket timestamp mode and counter capability;
- journal/owner token, action ID, absolute expiry and rollback identity;
- evidence directory and manifest hash.

The seal must fail closed if `/proc/self/ns/net`, the externally established
host identity, or any post-creation namespace identity is missing, malformed or
equal to the wrong namespace. There is no host-namespace fallback.

## Honeypot and redirect resolution

The current loopback provider is **not** a Stage-B listener: a socket on
`127.0.0.1` in the controller namespace cannot receive traffic arriving on
`ha-r0` for `10.250.42.20`. M2 therefore requires either a provider running in
the receiver/deception namespace and binding its approved namespace-local
address, or a separately approved deception namespace plus a DNAT path. A
`redirect` rule is only appropriate when the service is local to the NAT
namespace; it is not a substitute for cross-namespace DNAT. No M2 redirect
operation is included in the current approval proposal.

## Proposed bounded procedure

1. Run read-only preflight and save the host baseline.
2. Obtain the signed pre-creation approval.
3. Create only the three named namespaces and four named veths for passive Stage A.
4. Establish the post-creation identity seal and verify the source→gateway→receiver path.
5. Run three benign connectivity checks before any action.
6. Qualify passive capture and M1 feature/inference provenance first.
7. Stop if the detector does not genuinely propose an action; do not force one.
8. If and only if a separate action authorization exists, arm the watchdog, persist intent, apply one owned action, verify effect, expire/rollback, and verify recovery.
9. Stop before M2 redirect unless a second approval names the deception namespace, listener address, NAT namespace, exact DNAT/redirect rule, return path and rollback owner; prove protected-network and Internet egress are unavailable first.
10. Restore connectivity, remove only owned resources, compare host snapshots, hash evidence, and preserve failures.

No live command is executable from this template until the operator has
completed the fields and supplied specific approval for the exact action class.
