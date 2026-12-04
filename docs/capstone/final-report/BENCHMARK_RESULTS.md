# Benchmark results

Results are from `HN-AISS-BENCH-20261204-002`; the raw run directory and
manifest are external to Git under `/tmp`. They must be copied to durable
evidence storage before publication. Numeric values below are populated from
that immutable run after the final code commit.

| Case | Repetitions | Mean throughput | Ingest p50 | Interpretation |
|---|---:|---:|---:|---|
| Metrics disabled | 5 | recorded in `summary.json` | recorded in `summary.json` | matched baseline |
| Metrics enabled | 5 | recorded in `summary.json` | recorded in `summary.json` | bounded telemetry overhead |

API health latency is reported as p50/p95/p99/min/max in `api-latency.json`.
The generated F12 figure compares the two throughput distributions. These are
synthetic rootless performance measurements; they do not establish live
capture capacity, detector quality, or production performance.

