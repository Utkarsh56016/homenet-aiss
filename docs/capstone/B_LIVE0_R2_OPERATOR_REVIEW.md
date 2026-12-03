# B-LIVE0 owned-lab R2 review procedure

**Disposition** — Procedure for separate human review. Execution is
blocked pending R2 authorization and an instrumented candidate source.
This sprint supplies only a rootless fixture checker and never opens a
live capture socket. B5 processing timestamps cannot substitute for the
candidate telemetry.

## Approval and preflight

1. Allocate a new private run directory outside Git and separate from the
   S9 and Milestone A archives. Record run ID, checked-out commit,
   candidate and reference executable hashes, kernel, iproute2, libpcap,
   CPU architecture, clock assumptions, interface filter and snaplen.
2. Require a reviewer to approve the exact candidate binary, reference
   capture binary and arguments, maximum 60 s per segment and maximum
   two segments per attempt. Use only the existing, independently
   verified owned lab topology and a single observer tap on
   `hn-aiss-observer/ha-o0`. Permit only IPv4 ICMP between the approved
   owned pair `10.250.42.10` and `10.250.42.20`. No new interfaces,
   namespace edits, firewall rules, physical interfaces, external traffic
   or other address scope. Any generated benign probe requires named R2
   approval. Do not proceed when topology differs from the accepted lab.
3. Independently record host PID 1 and observer network namespace
   identities, boot ID, observer interfaces/veth peers, link type,
   interface index and both device binding tuples. Verify no external
   route or bridge uplink. Use the already-reviewed read-only topology
   checks in the [Milestone A runbook](MILESTONE_A_MONITORING_RUNBOOK.md).
   Record production-worker inactivity before and after. The worker
   remains unauthorized during this procedure.

Gather before and after snapshots, with commands and exit codes recorded.
The host link/route checks are read-only. Firewall listing requires separate
operator authorization for inspection if the ordinary user cannot read it.
Never use a command that installs, removes or reloads rules.

| Evidence | Check |
| --- | --- |
| Host links and addresses | `ip -j -d link show` and `ip -j addr show`. Compare identity, bridge/veth membership, administrative flags and addressing. Counter changes are not structural changes. |
| Host IPv4 and IPv6 routes | `ip -j -4 route show table all` and `ip -j -6 route show table all`. Preserve raw output and review stable forwarding inputs and paths. |
| Host routing policy | `ip -j -4 rule show` and `ip -j -6 rule show`. Preserve and compare both inventories. |
| Firewall configuration | Independently record host `nft -j -a -y list ruleset` before/after if approved. Require unchanged structure. Use only the previously reviewed R3-2C counter-only rule for explanatory normalization, with raw snapshots retained. [R3-2C acceptance](inspection/R3_2C_DISPOSABLE_KERNEL_ACCEPTANCE_2026-12-02.md) |
| Worker state | `systemctl show --property=ActiveState --value homenet-s8-worker.service`, expecting `inactive`. |
| Existing evidence | Reverify historical manifests read-only and keep the new run in its own directory. |

A missing required snapshot or unavailable firewall verification leaves
the run inconclusive. Record the missing evidence and stop for review.

## Acquisition plan for review

- Independently establish the candidate backend's timestamp metadata.
  Accept only supported kernel host UTC origin and declared nanosecond
  or microsecond precision. Record both source choice and actual interface
  support. Software host timestamps need not be hardware wire time.
  Capture the backend-provided original/captured lengths, Ethernet link
  type and snaplen. Do not infer original length from decoded bytes.
  Pin `DLT_EN10MB` and record read-only GRO/GSO, VLAN and other relevant
  offload context. Unresolved length or framing differences are grounds
  for exclusion. Leave offload settings in place.
- Verify instrumentation assigns the frame ordinal before enqueue,
  captures a digest of the full observed Ethernet bytes without persisting
  payloads in event records, and records actual socket-ready and stop-
  acceptance boundaries. Record paired UTC, monotonic and boottime around
  boundaries and periodically through the session, including uncertainty
  of sampling. Record kernel counters from the candidate socket and
  parser/queue counts at shutdown. Unsupported counts are unknown.
- Use a separately started and parameter-pinned reference capture on
  the same `ha-o0` tap, same reviewed filter, full-frame snaplen and
  classic Ethernet PCAP with known timestamp precision. Use a second
  capture implementation and socket. Record its own socket readiness,
  closure, versions, packet counts and loss counters. Cap duration,
  output size and process lifetime independently. Capture actual commands
  in the approved procedure. For example the reference tool selection
  may use tcpdump after verifying `-J`/timestamp options, but a
  specific backend, executable and precision must be pinned in review.
- Prove the intersection of independently measured candidate and
  reference readiness intervals. Evaluate only complete five-second
  bins in their intersection. Use a quiet baseline, a separately approved
  bounded benign bidirectional probe, one rotation and one ordinary
  stop/restart. Verify ordering, direction, frame bytes/metadata
  correspondence and exact bin membership. Keep duplicates as separate
  ordinals if they represent distinct observed packets. If repeats
  cannot be matched uniquely or capture methods do not share a trusted
  clock basis, classify the interval as inconclusive.
- Document finite positive rotation gaps and exclude affected intervals.
  Exclude unknown loss, nonzero parser or queue drops, kernel counter
  ambiguity, interface or binding changes, unexpected overlaps or clock
  discontinuities. Pair samples can miss a transient wall-clock step
  between observations. Independent clock traces or measured uncertainty
  bounds are needed before accepting a lab interval. A zero drop counter
  alone cannot prove capture continuity or physical delivery.

The eventual approved recipe must include the exact process launch and
cleanup commands for the selected instrumented candidate and reference.
Those binaries and their capability/clock proofs are prerequisites.
Legacy B5 plus an arbitrary reference recording is insufficient. No
capture should be started with the recipe incomplete.

## Stop, seal and report

Stop at any scope mismatch, missing or uncertain instrumentation, loss,
privilege error, unexpected host state, stale worker observation or
resource cap. Stop only the named new capture processes with their
reviewed stop procedure, verify exit, leave namespaces and rules alone,
and preserve failed evidence. Finalize raw logs, PCAP, paired counts,
clock samples, observer identities, source hashes, host snapshots,
operator command log and all exclusions under a new SHA-256 manifest.

An independent reviewer evaluates exact source identities, per-packet
pairing, timestamp/resolution uncertainty, valid half-open windows,
count/loss provenance and no host change. A successful run applies only
to the approved observer path and workload. It leaves B2 science, B3
operational scoring, canonical IF/AE and D/R3 actuation at their own
reviews.

Primary technical references describe platform-specific clock origins and
counter limitations. [libpcap timestamps](https://github.com/the-tcpdump-group/libpcap/blob/master/pcap-tstamp.manmisc.in) ·
[libpcap packet statistics](https://github.com/the-tcpdump-group/libpcap/blob/master/pcap_stats.3pcap.in) ·
[Linux timestamping](https://www.kernel.org/doc/html/latest/networking/timestamping.html)
