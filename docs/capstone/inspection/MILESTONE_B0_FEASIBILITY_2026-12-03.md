# Milestone B0 feasibility and research-gap decision

**Decision date** — 2026-12-03. **Scope** — Research review and specification.
Baseline `8aa25e9e1983127581f88f1cc2ab8526122745d1`. B0 documents a feasible
prospective path. Approval for B1 implementation, collection, model fitting,
live scoring, and actuation is separate.

## Evidence reviewed

- Milestone A local sealed source
  `~/HN-AISS-MILESTONE-A-LIVE-e8S0vGhQ`. All 69 manifest entries verified
  read-only. Manifest SHA-256
  `4998d583ba927930098b7e541ab2dd0f2a5c700562889637e25c1099c85e4f59`.
  `MILESTONE_A_ACCEPTANCE.json`, `a4-finalization/summary.json`,
  `a5-resource/summary.json`, and `a7-recovery/summary.json` describe
  supervised capture, 1,200.847 s bounded uptime, 23 completed sessions,
  0 failures, 21 original sessions preserved across restart and two new
  sessions. Across the 23 JSONL files, the field audit found 23 starts,
  23 stops, 12 packet observations, two device observations and ten
  device updates. All 12 packets are parsed IPv4 ICMP, 98 bytes under B5's
  decoded-length convention. The two endpoint pairs agree across samples.
  Source/destination ports, ARP operation and parse error message are null.
  Zero reported queue drops, parser errors and an inactive production
  worker were recorded. Kernel capture loss and rotation loss were not
  independently measured. The resource sample is mostly idle and not an
  estimate of detector performance or 24/7 reliability.
- S9 sealed source `~/HN-AISS-P3-S9-nkqS3GO9` also verified read-only.
  Manifest SHA-256
  `4ce44c8851752fe8706e6de98042837643f7b509baf2276dfa5e629b761fca27`.
  It shows bounded passive capture and offline fixture decisions.
- V1 held-out owned-lab burst had 400 observed packets and **0/3**
  anomalous windows. The Task E diagnosis found sensitivity to sparse
  boundary calibration and score saturation in that setup. V2 held-out
  benign data produced **10/28** flagged windows (35.7%) with rate and
  payload size confounded in the earlier design. Correlated windows
  cannot identify an operational false-alert rate. Reusing either held-out
  run to tune a new candidate removes its independence.
  [V1 result](LAB_WINDOW_V1_HELDOUT_BURST_NEGATIVE_RESULT_2026-12-02.md) ·
  [V2 result](LAB_WINDOW_V2_FIRST_BENIGN_HELDOUT_NEGATIVE_RESULT_2026-12-02.md)
- Existing V1/V2 code provides precedents for train-only scaling,
  validation-only thresholds, session manifests, output provenance and
  replay/capture separation. V1 uses fixed five-second windows for the
  one endpoint pair and includes IAT/length statistics. V2 uses four
  ordered features and excludes first and last occupied bins. Bracketing
  by packet timestamps provides no backend coverage or loss proof.
  Current watchers are experimental results producers, not a
  per-device release contract or a transactional cursor over Milestone A.
  [V1 features](../../../src/homenet_aiss/lab_live/features.py) ·
  [V1 training](../../../src/homenet_aiss/lab_live/model.py) ·
  [V2 contract](../LAB_WINDOW_V2_CONTRACT_AND_PROTOCOL.md) ·
  [V2 training](../../../src/homenet_aiss/lab_live/v2_model.py) ·
  [V2 score provenance](../../../src/homenet_aiss/lab_live/v2_shadow.py)
- The research roadmap keeps frozen Track A/RQ1/RQ2 and the scoped
  RQ4 systems contract separate from new live work. The frozen decision
  adapter verifies model artifacts and fixed thresholds. Its threshold
  utilities and metrics inform reporting conventions while preserving the
  governed protocol. [Research roadmap](../../../.planning/ROADMAP.md) ·
  [Track A freeze](../../../research/contracts/track-a-freeze-manifest.json) ·
  [Model/threshold/policy contract](../../../research/contracts/model-threshold-policy-contract.json) ·
  [Frozen evaluation adapter](../../../src/homenet_aiss/evaluation/detector_adapter.py)

## Feasibility choice

| Path | Scientific benefit | Missing requirements and decision |
| --- | --- | --- |
| Canonical packet-to-115 with frozen N-BaIoT IF/AE | Could test transfer under exact feature semantics and approved device-to-model binding. It would preserve comparability of frozen *input definitions*; transfer validity would still have to be measured independently. | The original generator/trace is missing. Pinned public Kitsune emits 100 native values with the H update disabled. Historical radius and HH/HpHp std-versus-var semantics and output ordering remain uncertain. The compatibility prose 70/35/10 and matrix 90/15/10 disagree. Current B5 clocks, lengths and keys lack the evidence to reproduce historical vector semantics. **NO-GO.** |
| Separately trained device windows | Small, explicit real-source contract, direct feature/window oracle, and local benign false-alert and resource measurements. No historical feature guess. | New supervised capture provenance and an enrolled-device manifest are required. New independent training/calibration/test collections and scoped review are essential. Results are lab-profile and feature-contract specific. **GO to propose B1 rootless feature-only work. Live scoring remains NO-GO.** |

B6-B1 demonstrates 674 primitive comparisons against a pinned reference,
including the newer squared-variance radius, with no original full-vector
oracle. `stream_stats.py` implements decayed moments, covariance, current
reference radius and caller-managed keyed state with a capacity guard.
It provides useful primitive tests and no verified original per-packet
update ordering, stream-key routing, warm-up/restart behavior or H family
reproduction. Do not restore the H column by copying, padding or renaming
another family. Canonical reconsideration requires an independently
authenticated original executable or original packet/vector trace and
warm-up state, an audited correction to the compatibility accounting,
predeclared all-column parity across protocol, time, order and reset cases,
and a separately accepted device/artifact mapping. Keep any native-100
reference study separate. [B6-A lock](../../../research/compatibility/b6a-115-feature-compatibility-lock.md) ·
[B6-A matrix](../../../research/compatibility/b6a-115-feature-compatibility-matrix.json) ·
[B6-B1 parity contract](../../../research/compatibility/b6b1-reference-parity-contract.md) ·
[Parity result](../../../research/compatibility/b6b1-reference-parity-results.json) ·
[S6-0 review](S6_0_ORACLE_PROVENANCE_REVIEW_2026-12-02.md) ·
[Primitive implementation](../../../src/homenet_aiss/ingestion/stream_stats.py)

Primary context includes the [UCI N-BaIoT dataset](https://archive.ics.uci.edu/dataset/442/detection+of+iot+botnet+attacks+n+baiot),
[original paper](https://arxiv.org/abs/1805.03409), and
[pinned public Kitsune extractor](https://github.com/ymirsky/Kitsune-py/blob/f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0/netStat.py).
These sources identify the benchmark and related implementation lineage.
The historical generator remains unverified.

## Risk register

| Risk and owner | Verification or stop condition |
| --- | --- |
| Timestamp origin, truncation, packet coverage — capture reviewer | Independent same-tap evidence validates timestamp origin, clock continuity, bytes, ordinals and exact membership. Unknown clocks/length/loss produce abstentions. |
| Conflicting identity, address reuse and physical-device transfer — operator | Approved binding and topology change checks, no automatic learning, and a new evaluation for new devices. No score on unidentified traffic. |
| Rotation, data loss and revision ambiguity — B1 implementer | Preserve gaps and failure receipts, deterministic keys and atomic checkpoints, no silent splice, no source writes. |
| Benign novelty, little data, correlation and out-of-distribution support — research reviewer | Independently scheduled factorial samples, per-cell and per-binding reporting, grouped uncertainty and explicit coverage. Do not let a small in-domain sample qualify broader use. |
| Split leakage or adapting to held-out negatives — research reviewer | Immutable grouped split/source manifest and access log. Any post-holdout change requires new independent evidence. |
| Resource exhaustion and catch-up lag — operator and implementer | Fixed bounds and failure states, saturation tests, repeatable nominal/overload measurements on the target laptop. Observer stays independent. |
| Overclaiming security effectiveness or bridging to a worker — release reviewer | Scores remain experimental and `SHADOW_NO_ACTION`. Keep frozen offline inference and containment structurally separate. R3-2C qualification applies only to the disposable test and does not authorize the production worker. |

B0 status is **review complete, B1 not started**. The next decision is
whether to authorize the feature-only, rootless B1 scope under the proposed
contract. No B0 result advances canonical inference, production decisions,
or enforcement. [Architecture and data contract](../MILESTONE_B0_DATA_CONTRACT.md) ·
[Protocol and B1 plan](../MILESTONE_B0_EXPERIMENT_AND_B1_PLAN.md)

## Verification record

Local Markdown references resolve and the original 69-file Milestone A
manifest and S9 manifest both verified. The B6-A compatibility,
B6-B1 primitive parity and rootless PCAP replay regression selection passed
21 tests. These checks exercise the existing baseline and do not test the
proposed B1 design.

```sh
(cd "$HOME/HN-AISS-MILESTONE-A-LIVE-e8S0vGhQ" && sha256sum -c --strict --quiet SHA256SUMS)
(cd "$HOME/HN-AISS-P3-S9-nkqS3GO9" && sha256sum -c --strict --quiet SHA256SUMS)
PYTHONPATH=src HOMENET_AISS_RESOURCE_ROOT=/home/mishaz/Documents/homenet-aiss \
  /home/mishaz/Documents/homenet-aiss/.venv/bin/python -m pytest -q \
  tests/test_b6a_feature_contract.py tests/test_stream_stats_reference_parity.py tests/test_pcap_replay.py
```
