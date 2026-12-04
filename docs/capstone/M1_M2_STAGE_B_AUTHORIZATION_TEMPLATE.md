# M1 + M2 Stage-B authorization template (Stage-A precreation slice)

**Status: `STAGE_A_PREPARED_NOT_APPROVED`.** This is an operator-review
package, not permission to run `sudo`, create namespaces, capture packets,
install nftables rules or redirect traffic. The current Codex increment did not
execute any privileged operation. Stage B enforcement and Stage C deception /
redirect are explicitly outside this package.

Read-only preflight completed at `2026-12-04T03:48:16Z` and was refreshed for
package preparation at `2026-12-04T03:55:59Z`. It is recorded in
[`M1_M2_STAGE_B_READ_ONLY_PREFLIGHT.md`](M1_M2_STAGE_B_READ_ONLY_PREFLIGHT.md)
and the ignored local summary under
`evidence/final-observability/stage-b/M1-M2-PREFLIGHT-20261204/`.
The exact Stage-A command, verification, watchdog, cleanup and evidence
procedure is [`M1_M2_STAGE_A_PASSIVE_PROCEDURE.md`](M1_M2_STAGE_A_PASSIVE_PROCEDURE.md).

## Pre-creation approval

The operator must fill and sign every value below before resource creation.

| Field | Required value |
|---|---|
| Qualification source commit (reviewed baseline) | `b8c875705a7a1f4a0f2f611673494972b54d7347` |
| Package revision | Documentation-only package refresh; if approval occurs after this package is committed, regenerate and sign against the exact package/HEAD revision while retaining the reviewed source commit above |
| Host identity | Self namespace inode observed as `4026531833`; `/proc/1/ns/net` returned `Permission denied`; externally established initial-host inode remains `UNKNOWN` and must be obtained by the narrowly scoped privileged read-only check before approval |
| Host nftables baseline | Unprivileged JSON inventory returned `Operation not permitted`; baseline remains `UNKNOWN` and must be obtained by the narrowly scoped privileged read-only check before approval |
| Namespaces | `hn-aiss-source`, `hn-aiss-gateway`, `hn-aiss-receiver` only |
| Veths | `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0` only |
| Address segments | `10.250.42.0/29`, `10.250.42.8/29`, `10.250.42.16/29` only |
| Endpoints | source `10.250.42.10`, gateway `10.250.42.9`/`10.250.42.17`, receiver `10.250.42.20` |
| Capture scope | Receiver `ha-r0`; ICMP-only filter `ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20` |
| Permitted actions | **Stage A only:** create/read/rollback only the three disposable namespaces and four veths, passive ICMP observation on receiver `ha-r0`, and no enforcement. No nftables/tc changes, S8 worker, BLOCK, RATE_LIMIT, REDIRECT, DNAT, deception listener, public service, or production worker. Stage B and M2 require separate packages. |
| Maximum duration | 30 seconds, with action TTL no greater than the approved value and no more than 30 seconds |
| Watchdog | Independent process identity, readiness proof, deadline and emergency stop path |
| Evidence root | Proposed fresh directory `~/HN-AISS-M1-M2-STAGE-A-20261204-<unique>`; never reuse or modify sealed Stage-A/Stage-B evidence |
| Host baseline | Read-only links, routes, addresses, ruleset, firewall and process snapshots |
| Stop conditions | Any identity, ownership, route, filter, watchdog, journal, timeout or cleanup uncertainty |
| Proposed approval expiry | `2026-12-04T04:25:59Z` (30 minutes after the package-refresh observation); regenerate if approval occurs later or the reviewed source changes |
| Approval | Named operator, reviewer, approval timestamp and expiry are still **PENDING** |

The host read-only inventory also observed `/usr/bin/ip` (iproute2 7.3.0),
`/usr/bin/nft` (1.1.7) and `/usr/bin/tcpdump` (4.99.7/libpcap 1.11.0), but the
unprivileged nftables inventory returned `Operation not permitted`. These are
candidate tool identities, not an approved baseline.

### Narrow privileged read-only gate (not yet executed)

The ordinary account cannot establish the initial-host identity or read the
host nftables ruleset. After explicit operator approval for **these read-only
commands only**, run them with non-interactive sudo and save stdout, stderr,
exit status, command path and executable hash in the fresh preflight evidence:

```text
sudo -n /usr/bin/stat -Lc '%i %F %n' /proc/1/ns/net
sudo -n /usr/bin/nft -j -a -y list ruleset
sudo -n /usr/bin/ip -j -d link show
sudo -n /usr/bin/ip -j -4 addr show
sudo -n /usr/bin/ip -j -4 route show table all
sudo -n /usr/bin/ip netns list
```

Do not use `sudo -S`, embed a password, or treat a supplied password as
standing authorization. A missing permission, malformed output, command error,
or mismatch between the externally read PID-1 inode and the approved host
identity is a fail-closed stop. The ordinary-account
`/proc/self/ns/net` observation remains required and is not replaced by the
privileged check. No command above creates namespaces, changes links, changes
routes, changes nftables, or opens a capture socket.

The final package revision is documentation-only relative to the reviewed
qualification source commit above. The operator must regenerate and re-sign
the package if the source or current HEAD changes before approval.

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

## Stage-A bounded procedure

Follow [`M1_M2_STAGE_A_PASSIVE_PROCEDURE.md`](M1_M2_STAGE_A_PASSIVE_PROCEDURE.md)
exactly. It is limited to the three-namespace source → gateway → receiver
topology, passive ICMP observation and owned-resource cleanup. It does not arm
or invoke any S8 executor, nftables/tc transport, deception provider, redirect,
DNAT, or action worker. A separate action-specific authorization is required
for every later Stage-B or M2 operation.

No live command is executable from this template until the operator has
completed the fields and supplied specific approval for the exact action class.
