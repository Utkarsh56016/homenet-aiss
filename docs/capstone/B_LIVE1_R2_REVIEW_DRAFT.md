# B-LIVE1 R2 operator review draft

Disposition: BLOCKED. This document is for review and has not been executed.
The separate approval for a capture run has not been granted.

The scoped observer is hn-aiss-observer, interface ha-o0, with this fixed
filter:

```text
ip and icmp and host 10.250.42.10 and host 10.250.42.20
```

The candidate prototype uses libpcap host timestamps with requested
nanosecond precision, Ethernet link type, 65535-byte snaplen and a
nonblocking selectable descriptor. Its process supervisor uses a
60-second maximum segment duration and the source limits each segment to
4096 frames and 2 MiB of captured frame bytes. Interface-specific clock
origin, loss counters and stop-time buffered packets remain unverified.
The candidate event receipt currently records unknown queue loss because
stop-time capture buffer accounting remains unresolved. The existing
fixture oracle intentionally refuses OFFLINE_REVIEW source receipts.

Read-only local inventory on 2026-12-03 found:

| Tool | Version | SHA-256 |
| --- | --- | --- |
| /usr/bin/tcpdump | 4.99.7 | fa55684867833af00470e439920c0bf6b5981a8019a7daa0e24cbeaa7af503df |
| /usr/bin/dumpcap | 4.7.4 | a7252fee4ea20c5f369e7b7a00ac0248ee5746c087b37890f0a867af7d242614 |
| /usr/lib/libpcap.so.1.11.0 | 1.11.0 | 62ad603d0d0441cdec832b01caa2567e258f43ff68f7d9a4925e2e591dba8082 |

These values must be rechecked immediately before any approved run. Separate
processes and capture sockets share the kernel and libpcap. They cannot
prove physical-wire completeness or eliminate common-mode errors. Hardware
offload, timestamp origin and interface drop-counter semantics require
actual interface-specific validation.

The following reference command is a review candidate only. The namespace
entry mechanism, supervisor, output directory, socket-ready protocol,
capture privilege, actual interface capability and independent reference
receipt are unresolved. It must not be run until each is approved and
filled in with an exact reviewed executable procedure.

```text
/usr/bin/tcpdump -i ha-o0 -p -s 65535 -y EN10MB --nano -U -w <new-reference.pcap> 'ip and icmp and host 10.250.42.10 and host 10.250.42.20'
```

Candidate invocation is unresolved pending implementation review, actual
source and executable hashes, namespace and host identity verification,
and independently bounded capture and cleanup. A separate hard limit for
reference duration, bytes and process lifetime is also required. Use only a
new evidence directory and separately seal the candidate events, candidate
receipt, reference PCAP and independent reference receipt.

Before any future run, the human reviewer must approve the exact commands,
privilege boundary, namespace inode, host inode, interface indices, boot ID,
binding file, duration, paths and resource limits. Record read-only host link,
address, IPv4/IPv6 route and routing-rule inventories, separately authorized
firewall snapshots, worker inactivity, executable hashes and clock context
before and after. Stop named newly created capture processes only. A missing
snapshot, loss counter, readiness boundary, scope identity or stop result
leaves the affected interval inconclusive. Preserve all failed attempts.
The future procedure must specify bounded SIGINT and escalation, checked
exit status and a SHA-256 evidence manifest.

Useful reference descriptions are available from
[libpcap nonblocking capture](https://www.tcpdump.org/manpages/pcap_setnonblock.3pcap.html),
[libpcap timestamps](https://github.com/the-tcpdump-group/libpcap/blob/master/pcap-tstamp.manmisc.in),
and [libpcap packet statistics](https://github.com/the-tcpdump-group/libpcap/blob/master/pcap_stats.3pcap.in).
