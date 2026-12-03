# LIVE_OPERATIONAL_V1 disposable qualification package

This is a review package only. It was not executed. It does not authorize raw
capture, namespace creation, traffic generation, nftables, or S8 activation.

## Candidate topology (requires independent approval)

| Role | Candidate identity | Required proof |
| --- | --- | --- |
| source workload | owned sender namespace/process | namespace inode, owner record |
| gateway/observer | owned laptop namespace | externally pinned namespace inode |
| receiver | `hn-aiss-receiver` / `ha-r0` | inode and interface identity |
| source IPv4 | `10.250.42.10` | read-only address snapshot |
| receiver IPv4 | `10.250.42.20` | read-only address snapshot |
| traffic | IPv4 ICMP echo-request only | generator command and packet filter |

These values are carried forward from the reviewed R3/S8 lab design and are
not assumed to exist on this checkout. Any mismatch is an immediate stop.

## Read-only preflight inventory

The operator must record command paths, versions, hashes, and exit status before
creating any namespace or opening a capture socket:

```bash
uname -a
id -u; id -g; id
command -v ip; ip -V
command -v nft; nft --version
command -v tcpdump; tcpdump --version | head -1
python --version
readlink /proc/self/ns/net
ip -br link
ip -br addr
ip netns list
```

The approved observer process must verify its own namespace inode and the
externally pinned host identity without assuming `/proc/1` is host PID 1. The
source/receiver namespace inode, interface MAC, IPv4 address, and route must be
captured into a signed preflight record. The host ruleset snapshot must be
saved before and after and compared byte-for-byte except for explicitly
documented dynamic counters.

## Capture-source contract

* candidate source: the reviewed B5 `LiveSniffer` callback path;
* BPF filter: `ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20`;
* maximum duration: 30 seconds until a separate review changes it;
* queue: bounded, with application drops recorded separately;
* timestamp: must be proven to be capture-time with precision and origin;
* kernel loss: explicit counter or `UNKNOWN`;
* process: pinned executable, loaded library hashes, and immutable receipt;
* stop: finite socket deadline, bounded drain, durable seal, and explicit
  inconclusive status when completeness cannot be established.

The current operational extractor labels B5 timestamps
`B5_APPLICATION_OBSERVATION_UTC`; therefore it is not yet a qualified source.

## Allowed workload and measurements

Only an operator-approved sender may issue bounded ICMP echo requests. Record
baseline, during, and after connectivity checks (three successful checks per
phase), packet counts, duplicate/ordinal gaps, timestamps, application queue
drops, kernel loss, and host namespace/firewall snapshots. No attack traffic or
held-out research data may be generated or used for threshold tuning.

## Failure-stop criteria

Stop immediately on namespace/interface/address mismatch, unknown ownership,
unsupported timestamp or kernel-counter semantics, process deadline expiry,
queue overflow, incomplete finalization, host ruleset change, watchdog loss,
foreign firewall object, unexpected route, or any uncertainty about rollback.

## External watchdog and recovery design

The watchdog must be a separately supervised process with a durable action/run
ID and absolute expiry. It must verify namespace inode and ownership before any
operation, record failed recovery instead of claiming success, and remove only
objects carrying the approved action owner. Controller termination must be
tested with `SIGKILL`; expiry and emergency rollback must be verified from a
fresh process. No in-process timer alone is sufficient.

## Authorization record template

The approving operator must fill a new immutable record containing: experiment
ID, commit SHA, executable/library hashes, namespace/interface/inode inventory,
source/destination/filter, maximum TTL, watchdog identity, authorized action
class, rollback command, host snapshots, connectivity checks, evidence path,
and explicit `R3_AUTHORIZED=true`. Without that record the result is
`BLOCKED_NOT_AUTHORIZED`.

The repository contains the unapproved placeholder
`research/gates/live-operational-v1-r3-authorization-template.json`. It has no
operator, inode, binary hash, watchdog, evidence directory, or approval time;
it cannot authorize execution.
