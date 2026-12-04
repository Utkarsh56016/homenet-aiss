# M6 Telemetry and Chart Feasibility

Audited commit: `ad530c6740ade1350afc887ea84ecf3822396c4a`.

## Available fields

| Field/group | Source | Type/units | Semantics and persistence | Chart feasibility |
|---|---|---|---|---|
| `submitted_packets`, `processed_packets` | `OperationalMetrics` | cumulative integer | Process-local; snapshot to `metrics.json` | Current-session counters only. |
| `application_queue_drops`, `parse_errors` | `OperationalMetrics` | cumulative integer | Process-local; persisted snapshots | Current-session counters; must not be confused with kernel drops. |
| `windows_emitted`, `complete_windows`, `incomplete_windows` | `OperationalMetrics` | cumulative integer | Process-local; snapshot | Current-session window summary. |
| `database_commits`, `action_dispatches` | `OperationalMetrics` | cumulative integer | Process-local; snapshot | Current-session summary. |
| `queue_depth`, `queue_high_water` | `OperationalMetrics` | gauge integer | Instantaneous/high-water; high-water monotonic per process | Gauge card; high-water does not form a time series. |
| `kernel_packets`, `kernel_drops` | capture/metrics | integer or `UNKNOWN` | Unsupported counters intentionally remain `UNKNOWN` | Do not chart as zero; display state. |
| `last_*_timestamp_utc` | metrics/runtime | ISO-8601 UTC | Last observed/processed/successful event | Freshness/staleness indicator. |
| `capture_session_id`, `capture_timestamp_origin` | B5/runtime | string | Session identity and timestamp declaration | Provenance badge, not numeric chart. |
| latency series | `OperationalMetrics` | bounded ms summary (min/p50/p95/p99/max) | Up to 4096 monotonic-duration samples; snapshot | Summary bars/box-like card; no historical timeline. |
| CPU user/system, peak RSS | `resource.getrusage` | seconds/bytes | Process cumulative CPU and peak RSS at snapshot | Current run resource card; not host-wide utilization. |
| model/version/schema/artifact digest | runtime state | strings | Verified artifact identity | Provenance panel. |
| policy/action/authorization | event/state | enums/nullable | Action proposal and explicit not-authorized boundary | State timeline if retained as events. |
| deception evidence | append-only hashed store | records/timestamps | Durable, paginated evidence metadata | Session timeline after filter API exists. |

## Missing or insufficient for dashboard charts

The current system does not retain a historical time-series database. It lacks
per-device throughput, score/threshold history, action latency history,
watchdog history, API request history, and time-range queries. A dashboard can
truthfully chart only current snapshots or values derived from event timestamps
already persisted. It cannot reconstruct a continuous chart after restart or
rotation.

## Proposed bounded chart contract

If the owner selects charts, retain a bounded append-only metric sample file or
SQLite table with: `sample_id`, `captured_at_utc`, monotonic sequence,
`runtime_id`, source provenance, metric name, numeric value, unit, and explicit
unknown reason. Rotate by age and byte count; retain manifests and never
coerce unsupported values to zero. Expose a read-only cursor endpoint. This is
an M6 implementation decision, not part of this audit.

## Source/provenance rules

* `LIVE_PACKET_OBSERVATION` is permitted only after the authorized B5 start
  barrier; `OFFLINE_REPLAY` is never a live chart series.
* `SIMULATED_OFFLINE` action receipts are visually distinct from kernel action.
* M5-L3 `INCONCLUSIVE` and `NOT_AUTHORIZED` must be chart annotations, not
  successful capability indicators.
* `UNKNOWN`, `UNAVAILABLE`, empty and stale are distinct states.
