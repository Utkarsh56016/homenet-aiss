# Milestone B0 live detector architecture and data contract

**Status** — Proposed for independent review on 2026-12-03. Reference baseline
`8aa25e9e1983127581f88f1cc2ab8526122745d1`. B0 establishes feasibility and
scope. Operational detection and containment remain unavailable.

## Observed input

The Milestone A [acceptance record](inspection/MILESTONE_B0_FEASIBILITY_2026-12-03.md)
covers 23 finalized sessions and 12 parsed packet events. All 12 are IPv4 ICMP,
98 bytes under B5's length convention, and show two consistent observed
MAC/IP pairs. Six records point in each IP direction. Those counts cannot
establish continuity, ingress/egress hardware direction, app identity, or
independent labels. Reviewers can run the local manifest check and field audit
in the decision record.

| Field or evidence | Semantics at baseline | Proposed use or limitation |
| --- | --- | --- |
| `CaptureEvent.timestamp_utc`, `PacketMetadata.timestamp_utc` | Logger constructs the envelope timestamp. Parser calls UTC now in the consumer. Session boundaries stamp setup/finalization. | Processing and lifecycle evidence. The sealed run provides no per-frame capture time or socket-open/close clock. |
| `capture_session_id`, `interface` | Writer-allocated rotated session ID and configured interface name. Spool config and receipts bind code, boot, interface and topology approval. | Useful provenance. A file/session ID is not a device key or proof of continuity. |
| `src_mac`, `dst_mac`, `src_ip`, `dst_ip` | Packet header observations, when parseable. ARP uses protocol addresses, with MAC from Ethernet if present. Device registry learns from the source. | Inputs to an explicit binding, with spoofing, namespace rebuild and address reuse risks. No identity learned from OUI or IP alone. |
| `ip_version`, `protocol`, `src_port`, `dst_port`, `arp_operation` | Parser-derived IPv4/IPv6, transport names and fallback labels. Ports are conditional on TCP/UDP. The sealed ICMP records have null ports and ARP operation. | Scoped ICMP features initially. Existing BPF only admits IPv4 ICMP between the owned pair. ICMP type/code/ID/sequence, fragment information and VLAN context are not recorded. Protocol/direction coverage outside the pair requires separate approval. |
| `packet_length` | `len(packet)` on the decoded Scapy object. | Use as a descriptive decoded length today. No separate captured/original length, link type, snaplen or truncation flag to establish comparable full Ethernet frame lengths. |
| `parse_status`, `error_message`, session counters | B5 distinguishes parser failures and bounded ingestion queue drops. Monitor seals complete sessions and verifies parsed count and hashes. | No kernel drop or rotation-gap measurement. No input sequence before queue insertion, exact retransmission ID, payload, TCP flags, RTT or authenticated ground truth. |

Code references include [packet types](../../src/homenet_aiss/ingestion/packet_types.py),
[B5 parser and queue](../../src/homenet_aiss/ingestion/sniffer.py),
[capture logger](../../src/homenet_aiss/ingestion/capture_log.py),
[monitor](../../src/homenet_aiss/ingestion/monitor.py), and
[PCAP replay](../../src/homenet_aiss/ingestion/pcap_replay.py). Current
replay overrides the packet timestamp from Scapy's `packet.time` through
floating-point seconds. The experimental [V1 converter](../../src/homenet_aiss/lab_live/features.py)
also uses that conversion. Neither establishes backend origin or parity at
exact bin boundaries. Capture timestamp precision does not imply accuracy.
[libpcap timestamp documentation](https://github.com/the-tcpdump-group/libpcap/blob/master/pcap-tstamp.manmisc.in)

## Proposed versioned input

B1 starts with offline contract fixtures and a feature-only replay reader.
The future live producer would write a separate event/receipt format beside
B5 under an independently approved source root. Leave the baseline B5 JSONL
schema, API and accepted evidence untouched.

- **Frame event.** Required fields are schema version, source kind
  (`LIVE_CAPTURE_EVENT` or `PCAP_REPLAY`), run and capture stream IDs,
  segment UUID, writer sequence, capture UTC epoch integer nanoseconds,
  timestamp origin and resolution, capture link type, snaplen, captured
  length, original length when available, truncation status, observed
  endpoint IPs/MACs, numeric IPv4 protocol and parse disposition.
  For live events also record userspace enqueue monotonic time with boot
  identity and parse wall/monotonic timestamps separately. Replay carries
  original capture time and a separate replay processing time. No float
  conversion in time normalization or bin assignment. A verified
  microsecond timestamp scales to nanoseconds with declared resolution.
  Reject missing, unverifiable or mixed timestamp origins, and refuse
  eligibility if clock continuity is unknown. No processing-time fallback.
- **Capture receipt.** Record code/config/filter hashes and exact filter,
  boot/namespace/interface identity, backend and timestamp source,
  link type and snaplen, verified coverage intervals using socket-ready
  and stop-acceptance markers mapped to capture time, paired wall/monotonic
  clock samples, first/last sequence, counters and sealed segment hash.
  Clock step, suspend, changed boot, missing coverage, unknown kernel
  loss status, sequence gap, parser loss or queue drops make affected
  windows ineligible. If loss or clock impact cannot be localized,
  invalidate the entire segment. Packet timestamps alone do not prove
  coverage. A known-good empty interval records `EMPTY`, without scoring.
- **Packet identity.** Assign sequence before the bounded enqueue so drops
  appear as gaps. Identity is source kind, run/stream/segment ID and sequence.
  Replay uses input digest and file ordinal within its own run. Retry of
  the same identity and bytes is idempotent. Same identity with changed
  immutable bytes is a conflict. Identical legitimate frames with different
  ordinals remain separate. No cross-interface content deduplication.
  A source may use one tap only at this stage.
- **Device binding.** Operator approves a versioned, time-scoped map of
  stable lab device ID to namespace/endpoint interface, expected MAC and
  IPv4, with the observer boot, namespace, interface and topology approval
  and binding hash. A packet may contribute once to each approved endpoint
  separately, as egress at the source and ingress at the destination.
  Scores and aggregates for each endpoint remain distinct. Require the
  approved pair, reject ambiguous, unknown, spoofed, changed or expired
  bindings and self-traffic. Rebinding closes the old stream boundary and
  creates a new reviewed binding and model association. MAC and IP
  agreement is limited lab attribution, with no hardware authentication.
- **Flow and window identity.** The scoped protocol relation is a
  directional key of topology epoch, device binding, direction, IPv4
  protocol and ordered endpoints. ICMP ports are absent. The key makes no
  transport-session claim and is not stored as a growing flow table.
  A window key binds schema/config, source kind, run and stream, segment
  ID, binding ID/version, and epoch-aligned start. Bins are half-open
  `[start,start+5s)`. Window source contains exact accepted ordinals
  and exclusion evidence.
- **Quality and order.** Use capture event time, with order determined by
  `(event_time_ns, ingress_sequence)`. Stage at most 1,024 entries and
  250 ms of reordering relative to the maximum received event time.
  Drain eligible entries in order and flush at verified coverage end.
  Input behind the watermark or overflow marks the affected bin
  ineligible, or the segment if impact is ambiguous. Once sealed, a
  window is immutable. Corrections live in documented successor attempts.

## Feature and resource contract

Proposed schema `B_DEVICE_WINDOW_V1` is separate from `LAB_WINDOW_V1/V2`
and the frozen canonical 115 columns. Its vector order is
`[packet_count, egress_fraction, captured_frame_mean_bytes]`.
Set count to the number of eligible physical observations attributed to
the device, egress fraction to sent count / total, and mean to the integer
sum of verified full captured Ethernet frame bytes divided by total.
Frame lengths require declared Ethernet framing and full capture under
the same semantics on live and replay. Keep the integer numerators and
denominators and compute the vector once as ordered finite float64.
Exclude empty and incomplete bins; a completely covered nonempty bin with
one packet is eligible. No missing-value imputation or use of device IDs
as model inputs. ICMP fraction is constant under this source filter.

| Resource or boundary | B1 proposed invariant |
| --- | --- |
| Identity and windows | At most 16 approved bindings and two open bins each. Per-bin count/sums only. No learned device or peer allocation. Exceeding a cap emits a bounded fault, with no affected score. |
| Input | One completed, verified segment at a time. At most 2 MiB on disk, 4,096 records per segment, 8 KiB per event and a 512-item ingest queue when approved live capture is introduced. Bounded reorder buffer independent of queue. |
| Rotation/restart | Only bins fully inside one verified continuous capture span are eligible. No carry-over at rotation, restart, clock break, capture-scope change or rebinding. Do not synthesize zero windows across gaps. Keep counts and exposure for excluded and empty intervals. |
| Backpressure and retention | Tail never blocks B5. Persist lag and explicit gap/overflow counts. Read only sealed inputs in the first design. Use a bounded 128 MiB derived-output budget including SQLite sidecars, with fail-closed write admission, bounded transactions and explicit archive/reset when capped. Never overwrite accepted evidence or silently skip inputs outside retention. |
| Recovery | Commit each result/exclusion and checkpoint in a single derived-store transaction. Digest-conflicting replay stops. Resume with the last committed input cursor; reread the last uncommitted immutable segment and use its original keys. If cursor/source hash cannot be reconciled or older required segments are missing, start a reviewed new generation and record the gap. |

Processing sealed segments makes this a continuous reader with delayed
scores in a future pilot. A 60-second segment budget does not establish
sub-second response. Shortening segments or trusting provisional windows
would need separate capture and coverage validation.

## Provenance and service separation

Every window or exclusion links the segment hash, selected ordered packet
ordinals and their canonical event digest, capture receipt and config
hash, device binding hash, code SHA and ordered feature contract hash.
The vector hash uses finite little-endian float64 bytes in declared order,
with signed zero normalized. The manifest defines canonical JSON
serialization for structured hashes, UTF-8, sorted keys, no non-finite
numbers, no insignificant whitespace, integer timestamps, and a schema
version for each record. Large sets use bounded ordinal ranges plus a
digest of the exact ordered membership.

A future score receipt binds that immutable window to exact scaler/model
and validation threshold hashes, training/split manifest hash, runtime
versions, collector/score timing, score direction/comparator, and any
abstention reason. Derive the idempotency key from the full window key,
vector hash, binding and model/threshold hashes; a conflicting duplicate
key fails closed. Status is `SHADOW_NO_ACTION`. No action receipt,
canonical inference request or offline decision-history row is created.
Existing `LIVE_PACKET_OBSERVATION`, `OFFLINE_DEMO`, V1/V2, and
`NOT_AUTHORIZED` statuses keep their current meanings.
