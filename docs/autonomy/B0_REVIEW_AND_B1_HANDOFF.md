# B0 review and B1 rootless feature-only handoff

**Recorded:** 2026-12-03 (Asia/Kolkata).
**Reviewed B0 head:** `607d821f248fd562d8659de6e11391d6f7586db7`; **engineering baseline:** Milestone A `8aa25e9e1983127581f88f1cc2ab8526122745d1`.
**Decision:** `B0_DOC_REVIEW_COMPLETE__B1_ROOTLESS_FEATURE_ONLY_FEASIBLE`. This is an **engineering scoping review**, not a science-gate or privileged-operator authorization. B1 implementation/tests not yet executed.

## Reviewed primary repository artifacts

- [B0 architecture, schema and provenance contract](https://github.com/Utkarsh56016/homenet-aiss/blob/607d821f248fd562d8659de6e11391d6f7586db7/docs/capstone/MILESTONE_B0_DATA_CONTRACT.md)
- [Prospective experimental protocol and four-module B1 plan](https://github.com/Utkarsh56016/homenet-aiss/blob/607d821f248fd562d8659de6e11391d6f7586db7/docs/capstone/MILESTONE_B0_EXPERIMENT_AND_B1_PLAN.md)
- [B0 feasibility decision and risks](https://github.com/Utkarsh56016/homenet-aiss/blob/607d821f248fd562d8659de6e11391d6f7586db7/docs/capstone/inspection/MILESTONE_B0_FEASIBILITY_2026-12-03.md)

B0 documentation reports 21 existing regression tests, valid 69-file Milestone A and S9 manifests, and preservation of 16 manuscript edits. The review directly read the pushed source documents; it did **not** rerun those local checks. B0 code diff contains only three new Markdown files and an additive `.planning/STATE.md` checkpoint.

## Facts, evidence, hypotheses, assumptions and unknowns

| Category | Item |
| --- | --- |
| Fact | Baseline B5 `PacketParser.parse` stamps processing UTC time; Scapy PCAP replay is separate. Historical Milestone A sessions contain only scoped IPv4 ICMP observations; they do not supply a verified live capture timestamp and socket coverage. |
| Evidence | Operator's 23 finalized Milestone A sessions, 12 packets (6 each direction), clean restart, zero reported queue/parse drops, 20-minute observed uptime and SHA-256 verification. Supports bounded passive monitoring, **not** ML accuracy or kernel packet-loss equivalence. |
| Candidate hypothesis | A new per-device 5 s three-feature window representation may distinguish a separately scheduled, controlled traffic deviation at a defensible benign false-alert burden. No outcome yet. |
| Design assumption | For rootless B1, independent synthetic/golden fixtures can provide **explicitly declared** coverage/time/origin metadata solely to exercise validation and abstention logic. Fixtures do not prove such metadata exists for the current live B5 path. |
| Unknown | Real packet event-time precision and origin; capture kernel/rotation gaps, full Ethernet length equivalence; robust device authenticity; prospective label quality; benign false-alert and attack/controlled-deviation detection; model overhead. |

## Four-module B1 scope: GO to design/implement and rootless-test, not to use in live policy

1. `b1_contract.py` — strict, versioned event/receipt/binding schema, deterministic identifiers/canonical hashes and fail-closed validation. Distinguish synthetic/fixture assertions from measured live source provenance.
2. `b1_replay.py` — pure, bounded PCAP/fixture event-time normalization, link type/length/truncation handling and source receipt ingestion. Independently hand-calculate test timestamps, including integer precision/ties and mixed-resolution rejection. No false claims about capture socket coverage from PCAP alone.
3. `b1_windows.py` — bounded ordering and 5 s half-open bins, approved bidirectional per-endpoint attribution, exactly ordered `B_DEVICE_WINDOW_V1` vector `[packet_count, egress_fraction, captured_frame_mean_bytes]`; unknown quality/identity abstentions and explicit excluded exposure.
4. `b1_store.py` — separate derived SQLite or equivalent bounded transactional store, idempotent cursor/windows/exclusions, crash/retry integrity and disk/sidecar budget, never touching B5/S9/A stores.

Implementation criteria: exact independent golden vectors/ordinals, split capture vs parse timestamps, no class/identity leakage, no invented zeros, no unbounded flow state, strict replay dedup semantics, rejection of malformed/stale/unknown IDs, rotation/reset/recovery, overflow and cap failures. Typed schemas and clock handling must match the reviewed B0 plan or differences must be documented and reviewed before modification.

## Specific B1 review cautions

- **Proof of coverage:** Packet timestamps and observed zero drops do **not** establish continuous healthy capture. Accept only independently substantiated coverage; otherwise mark windows `INELIGIBLE/ABSTAIN`. A rootless test may inject a verified-looking fixture receipt to test logic; this is not a verified kernel receipt.
- **Timing:** Preserve capture event time as integer ns when source supports it; preserve declared resolution/origin without assuming nanosecond *accuracy*. Existing `PacketMetadata.timestamp_utc` remains processing time. No fallback from missing event-time to processing time.
- **Frame lengths:** Existing `len(packet)` lacks verified Ethernet/full-frame and snaplen provenance. A mean-byte feature is invalid for unknown frame type/truncation.
- **Observation vs attribution:** An observed source/destination MAC/IP pair is a scoped lab enrollment input, not authenticated device identity. Packet may contribute to two distinct endpoint windows under a reviewed binding, never as a novel device learned from traffic.
- **Resource bound:** `<=16` bindings, at most two open bins per binding; strict 1,024-record / 250 ms reorder budget; 4,096-record sealed segment, 2 MiB hard size and 128 MiB derived-store budget as *proposed* numbers to verify, not achieved measurements.
- **Latency:** Reading sealed 60 s sessions inherently imposes delayed inference. No sub-second or end-to-end real-time claim.
- **Research governance:** Proposed 30+ independent held-out-run and false-alert/recall gate numbers are methodological candidates requiring scientific review *before* collection/training; B1 must not generate results presented as research confirmation.
- **Safety:** Do not create real monitoring services, change BPF/interface, use privileged capture, train or score any model, use production worker, or act on traffic. No historical evidence writes.

## Acceptance for the B1 engineering PR

- Fully rootless negative, regression and reference-fixture tests pass, with explicit command/output and SHA of exact code/fixtures.
- Independent expected-value tests for boundary, direction, aggregation, idempotency, corruption, clock, quality, resource and recovery.
- Existing B5/S9/A data surfaces and offline `OFFLINE_DEMO/SIMULATED_OFFLINE` remain unchanged; `V1/V2` remain shadow-only.
- New outputs live in **fresh** disposable paths; complete provenance, no hidden calibration and no feature-to-detector scores.
- Return changed paths, interfaces, risk register, limit tests, exact commit and clean worktree; stop before B2 acquisition or scoring.

**Merge order:** [B0 draft PR #9](https://github.com/Utkarsh56016/homenet-aiss/pull/9) should be reviewed and merged into the accepted Milestone A branch *before* [autonomy-documentation draft PR #8](https://github.com/Utkarsh56016/homenet-aiss/pull/8), or an equivalent carefully reviewed integration. Neither PR is an authorization artifact.

**Immediate reviewer output:** `B0 reviewed; B1 rootless feature-only scoping GO; operational live inference NO-GO; S8 production actuation NOT_AUTHORIZED`.
