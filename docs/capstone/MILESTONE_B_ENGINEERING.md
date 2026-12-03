# Milestone B rootless engineering sprint

Baseline `607d821f248fd562d8659de6e11391d6f7586db7` on the B0 review branch.
PR #8 was inspected read-only, including its autonomy roadmap, gate ledger
and B1 handoff. PR #9 supplies the ancestry for this sprint. The sprint
branch does not merge either PR.

## Scope and dependency plan

Use existing B0 semantics for a feature-only replay path. Implement
immutable contracts first, then build the PCAP reader and per-device
window engine independently. Integrate their outputs with a dedicated
derived store. B2 and B3 use separate TEST_ONLY interfaces. They can be
verified from fresh local fixtures. Existing runtime APIs and decision
paths remain outside the dependency graph.

```mermaid
flowchart LR
    C[B1 contracts and identities] --> R[Bounded PCAP reader]
    C --> W[Five-second device windows]
    R --> W
    E[External receipt and evidence digest] --> R
    W --> S[Derived SQLite windows and checkpoint]
    M[B2 TEST_ONLY candidates and calibration] --> H[B3 TEST_ONLY shadow receipts]
    S -. explicit test fixture input .-> H
```

| Module | Interface and responsibilities |
| --- | --- |
| `b1_contract.py` | Immutable `Frame`, `Receipt`, `Binding`, canonical JSON/SHA-256, exact timestamp precision and session/ordinal identity. |
| `b1_replay.py` | Strict bounded classic PCAP 2.4 and receipt inputs, both endian modes and microsecond/nanosecond record time. Source digest and ordinals are verified from the bytes used. Scope is untagged full Ethernet IPv4 ICMP. |
| `b1_windows.py` | `aggregate` accepts one bounded segment and reviewed binding map. Windows are epoch-aligned and half-open. Eligible vectors are `[packet_count, egress_fraction, captured_frame_mean_bytes]` with ordered finite little-endian float64 digests. Empty and ineligible records carry reasons and no feature vector. |
| `b1_store.py` | `FeatureStore.commit` atomically writes derived rows and a predecessor-linked checkpoint. Duplicate exact replays are idempotent; conflicting IDs, code/config changes, overlap and reversed coverage fail closed. Gaps are recorded in the segment checkpoint. |
| `b1_cli.py` | Explicit offline invocation. Verifies evidence digest, source directory separation and checkout HEAD. Stores and reports the fingerprint of the actual B1 source modules. |
| `b2_candidate.py` | Explicit TEST_ONLY model fitting and calibration. COUNT_MAD, KNN5 and a seeded Isolation Forest in bounded immutable numeric state. Grouped leak checks, development and held-out interfaces, validation-only threshold, denominators and exact binomial CI utility. |
| `b3_shadow.py` | `ShadowLedger.record` requires explicit TEST_ONLY and a typed, provenance-checked B1 replay row. It records a score or abstention once with source, binding, feature, model and calibration lineage and mode `SHADOW_NO_ACTION`. |

Editable source code has a fingerprint distinct from a Git SHA. Model
and score manifests record semantic hashes without a pickle loader.
Engineering fixture coverage is explicitly an external attestation.
Matching a digest proves byte identity. It does not establish that the
attestation is trustworthy, continuous, kernel-measured or valid for live
use. B1 supports supplied coverage and rejects missing bounds. Known but
unqualified coverage yields explicit ineligible rows. The CLI reports
`REPLAY_ATTESTATION_ONLY` or `UNQUALIFIED` and
`live_source_qualification=NOT_ESTABLISHED`.

## Rootless replay

Use new local fixture paths in a source directory and a separate private
directory for the derived database. The evidence input is required when
the receipt supplies its digest. The checked-out branch must match the
supplied Git SHA.

```sh
PYTHONPATH=src python -m homenet_aiss.lab_live.b1_cli \
  --pcap /path/source/fixture.pcap --receipt /path/source/receipt.json \
  --bindings /path/source/bindings.json \
  --coverage-evidence /path/source/TEST_ONLY-attestation.txt \
  --store /path/derived --segment-index 0 --code-commit "$(git rev-parse HEAD)"
```

For a subsequent segment supply the next index and
`--previous-sha256 <previous-source-digest>`. The integration test builds
a hand-packed fixture and computes expected features and hashes
independently from the implementation. No shipped command reads a live
B5 source, opens a capture socket, starts a worker, or invokes S8.

### Bounds and recovery

- B1 admits at most 2 MiB and 4,096 PCAP records, 16 approved bindings,
  a 1,024-entry reorder buffer with 250 ms tolerance and 128 segment bins.
  The engine has one mutable bin per device and bounded closed-bin lineage
  for the segment. Unknown binding, missing clock/loss proof, partial
  coverage and invalid sequence produce exclusion or explicit refusal.
- Storage has at most 256 checkpoints, a 4 MiB row-payload transaction
  bound, bounded result pages and a private single cooperating writer.
  The default 128 MiB budget allocates one-quarter to database pages.
  SQLite DELETE journaling and that conservative allocation leave room
  for rollback files. Reads verify row digests. Scope assumes the
  operator controls the private output directory and its filesystem.
- B3 stores at most 4,096 receipts in a separate bounded rollback-journal
  SQLite database. Invalid eligibility/lineage, stale input, scorer
  failure and unavailable model have explicit test outcomes. No runtime
  route, automatic scoring or action sink was added.

## Verification and release boundaries

The rootless checks cover exact independent window/vector digests,
sequence and clock rejection, malformed/truncated PCAP and receipt
refusal, immutable replay, stale/invalid windows, source and checkpoint
conflicts, retention and quota, transaction failure and abrupt process
exit, concurrent replay and reopening. B2 checks split leakage across
devices and acquisition groups, deterministic synthetic model state and
calibration. B3 checks decline paths and stored receipt idempotency,
including a real TEST_ONLY B2 candidate. The broad regression selection
includes the accepted observer, B5, FastAPI, SQLite, offline scoring and
simulated actions, V1/V2, compatibility and policy tests.

| Gate | Sprint disposition |
| --- | --- |
| B1 rootless feature-only engineering | Rootless fixtures and storage only. No independent live-source qualification. |
| B2 framework | TEST_ONLY evaluation infrastructure. Scientific accuracy and false-alert budgets remain pending prospective real data and authorization. |
| B3 infrastructure | TEST_ONLY, non-actuating replay receipts. Operational live inference remains NO-GO. |
| Canonical 115-feature frozen model path | NO-GO. Original generator and full vector parity remain unresolved. |
| S8 production and automatic containment | NOT_AUTHORIZED. |

The next decision is independent review of the engineering PR. A
subsequent evaluation requires a separate live-source scope decision,
event-time and coverage qualification, predeclared grouped science
protocol and authorized data acquisition. Frozen research and negative
V1/V2 results retain their existing interpretation.

## Independent review and fixes

The contract, replay, windows, candidate, shadow and CLI specialists
owned separate files. The lead owned the transactional store and
integration. Cross-module QA came from the CLI and shadow specialists
and a separate read-only audit agent.

| Finding | Fix and verification |
| --- | --- |
| Ordinal and predecessor checks allowed overlapping coverage. | The store rejects overlapping or reversed time ranges and retains the positive gap explicitly. Restart tests verify persisted gap metadata and old rows. |
| A device ID could be rebound while retaining a prior model or stream. | B1 pins the binding set across a stream. B2 model identity includes the binding digest, and B3 refuses mismatch before scoring or creating a ledger. Tests use a consistently rehashed rebound window. |
| Unobserved benign sessions lowered the session-any-alert rate. | Separate planned, observed and unobserved denominator counts. A fully excluded session leaves the observed fraction unchanged. |
| Provenance accepted a caller-supplied Git string, and an unrelated SQLite file could be opened first. | The CLI matches the requested commit against checkout HEAD and records the source bundle hash. The derived store verifies its application header before opening a nonempty database. Lock acquisition is time-bounded and reads verify stored row hashes. |

## Reproducing regression checks

The first broad pass reported one permissions regression fixture
failure. Its launch shell used umask 077 so the test's requested
mode 0755 directory was created private. The corrected environment
uses umask 022 within a private temporary run directory.

```bash
RUN="$(mktemp -d "$HOME/HN-AISS-MILESTONE-B-ROOTLESS-XXXXXXXX")" || exit 1
umask 022
export PYTHONPATH="$PWD/src"
export HOMENET_AISS_RESOURCE_ROOT=/home/mishaz/Documents/homenet-aiss
export HOMENET_AISS_RUNTIME_DIR="$RUN/runtime"
unset HOMENET_AISS_DB_PATH HOMENET_AISS_MONITOR_ROOT HOMENET_AISS_OBSERVER_ROOT \
  HOMENET_AISS_OBSERVER_FILE HOMENET_AISS_LAB_SHADOW_DB HOMENET_AISS_LAB_V2_DB
set -o pipefail
/home/mishaz/Documents/homenet-aiss/.venv/bin/python -m pytest -q --disable-warnings \
  tests/test_b1_*.py tests/test_b2_candidate.py tests/test_b3_shadow.py \
  tests/test_monitoring.py tests/test_live_ingestion.py tests/test_live_observer_api.py \
  tests/test_pcap_replay.py tests/test_web_console.py tests/test_service_and_api.py \
  tests/test_capstone_running_service.py tests/test_lab_live_shadow.py tests/test_lab_v2.py \
  tests/test_network_actions.py tests/test_nft_lab.py tests/test_panel_cli.py \
  tests/test_b6a_feature_contract.py tests/test_stream_stats_reference_parity.py \
  tests/test_rq2_policy_primitives.py tests/test_action_simulator.py \
  tests/test_demo_runtime.py tests/test_final_test_protection.py | tee "$RUN/pytest.log"
```

The final run against code `4b20f6a2653f5b6f76067393f6f5e2c2ac254627`
passed **356 tests** in 41.06 s. Of these, 92 were B1, 19 B2, 23 B3 and
222 existing regressions. Pytest reported 21,252 warnings with its warning
summary disabled. The isolated run retained stdout and its code SHA at
`~/HN-AISS-MILESTONE-B-ROOTLESS-cc7yz5LY`. The accepted 69-file Milestone A
and S9 manifests both verified again, and the original 16-file manuscript
diff hash remained unchanged. No privileged networking or independent
live-source qualification was performed.
