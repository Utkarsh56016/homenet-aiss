# M5 benchmark results

## Rootless ingestion and complete pipeline

| Configuration | Input packets | Mean throughput (packets/s) | 95% CI | Mean accepted | Mean rejected |
|---|---:|---:|---:|---:|---:|
| `complete_nonadaptive` | 100 | 1,261.76 | ±50.03 | 100 | 0 |
| `complete_nonadaptive` | 500 | 5,056.29 | ±120.27 | 500 | 0 |
| `complete_nonadaptive` | 1,000 | 8,244.25 | ±64.96 | 1,000 | 0 |
| `inference_policy_simulated` | 100 | 1,604.96 | ±37.05 | 100 | 0 |
| `inference_policy_simulated` | 500 | 6,038.07 | ±61.85 | 500 | 0 |
| `inference_policy_simulated` | 1,000 | 9,430.83 | ±121.56 | 1,000 | 0 |

The generator emits exactly the declared input count. Queue drops, duplicate
rejections and overflow rejections were zero in these bounded workloads.
These are rootless synthetic engineering measurements, not live capacity or
detection-quality results.

## Detector

The frozen operational threshold was `0.1416955166300703`; the artifact digest
was `0fb0e241c6b91233400b3dfedab1c7a0acd9461157e0476d57c3fa52a8ce16a7`.
Cold model-load p50 averaged 40.27 ms across five runs. Warm score latency p50
averaged 12.97 ms over 64 scores per run, with approximately 76.85 scores/s
under this single-threaded measurement. Scores are engineering outputs; no
precision, recall, F1 or detector-effectiveness claim is made.

## Policy, persistence and API

The complete nonadaptive pipeline recorded feature, detector, policy, simulated
receipt and SQLite timings in the raw samples. Mean policy p50 was below 0.01
ms in the measured rows; database commit p50 was approximately 0.69 ms in the
complete configuration. TestClient API p50/p95/p99 means were:

| Endpoint | p50 (ms) | p95 (ms) | p99 (ms) | Requests/run |
|---|---:|---:|---:|---:|
| `/v1/operational/health` | 3.225 | 3.570 | 4.400 | 100 |
| `/v1/operational/events` | 3.257 | 3.674 | 3.950 | 100 |
| `/v1/operational/lifecycle` | 2.611 | 2.946 | 3.259 | 100 |
| `/v1/adaptation/status` | 2.574 | 2.923 | 3.235 | 100 |

These are in-process TestClient measurements and must not be reported as
loopback HTTP-server latency.

## Deception and resilience

Loopback provider startup averaged 0.723 ms; the three protocol connection
latencies were sub-3 ms p95 per run; stop averaged 500.78 ms because the
provider uses bounded server shutdown. Five runs persisted three hashed events
each with `integrity=VERIFIED` and `ground_truth=UNKNOWN`. Ledger append
averaged 0.302 ms and restart recovery averaged 0.184 ms.

## Historical comparison

`HN-AISS-BENCH-20261204-002` remains a separate historical reference (15,860.14
packets/s disabled metrics; 15,663.14 enabled; API health p50 4.249758 ms).
It is not pooled with M5-001, which uses the current bridge-enabled checkout,
different workload sweep and explicit complete-pipeline persistence.

## Live closeout

The fresh M5 live preflight found host namespace inode `4026531833`, no
pre-existing `hn-aiss-*` namespaces or `ha-*` interfaces, and equal semantic
host baselines before/after. No live capture or privileged action was started
because a completed action-specific approval record was not present. Prior
Stage-A/B/C and S8 results remain references only; they are not fresh M5
repetitions. See [`M5_LIVE_CLOSEOUT.md`](M5_LIVE_CLOSEOUT.md).
