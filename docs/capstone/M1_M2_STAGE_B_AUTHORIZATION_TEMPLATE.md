# M1 + M2 Stage-B authorization template

**Status: `DRAFT_NOT_AUTHORIZED`.** This is an operator-review package, not
permission to run `sudo`, create namespaces, capture packets, install nftables
rules or redirect traffic. The current Codex increment did not execute any
privileged operation.

## Pre-creation approval

The operator must fill and sign every value below before resource creation.

| Field | Required value |
|---|---|
| Git commit | `b1ffc88` or the reviewed replacement commit; replace with the final pushed SHA before approval |
| Host identity | Actual host namespace inode, boot ID, kernel and tool versions; obtained read-only and independently recorded |
| Namespaces | `hn-aiss-source`, `hn-aiss-gateway`, `hn-aiss-receiver` only |
| Veths | `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0` only |
| Address segments | `10.250.42.0/29`, `10.250.42.8/29`, `10.250.42.16/29` only |
| Endpoints | source `10.250.42.10`, gateway `10.250.42.9`/`10.250.42.17`, receiver `10.250.42.20` |
| Capture scope | Receiver `ha-r0`; ICMP-only filter `ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20` |
| Permitted actions | Passive observation first; any BLOCK/RATE_LIMIT/REDIRECT action must be separately listed with owner and rollback |
| Maximum duration | 30 seconds, with action TTL no greater than the approved value and no more than 30 seconds |
| Watchdog | Independent process identity, readiness proof, deadline and emergency stop path |
| Evidence root | Fresh unique directory outside the repository's sealed historical evidence |
| Host baseline | Read-only links, routes, addresses, ruleset, firewall and process snapshots |
| Stop conditions | Any identity, ownership, route, filter, watchdog, journal, timeout or cleanup uncertainty |
| Approval | Named operator, reviewer, timestamp and expiry |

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

## Proposed bounded procedure

1. Run read-only preflight and save the host baseline.
2. Obtain the signed pre-creation approval.
3. Create only the three named namespaces and four named veths.
4. Establish the post-creation identity seal and verify the source→gateway→receiver path.
5. Run three benign connectivity checks before any action.
6. Qualify passive capture and M1 feature/inference provenance first.
7. Stop if the detector does not genuinely propose an action; do not force one.
8. If and only if a separate action authorization exists, arm the watchdog, persist intent, apply one owned action, verify effect, expire/rollback, and verify recovery.
9. For M2, use an explicitly approved deception CIDR and interface; prove protected-network and Internet egress are unavailable before any redirect.
10. Restore connectivity, remove only owned resources, compare host snapshots, hash evidence, and preserve failures.

No live command is executable from this template until the operator has
completed the fields and supplied specific approval for the exact action class.
