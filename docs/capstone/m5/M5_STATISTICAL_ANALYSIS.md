# M5 statistical analysis

The independent unit is one complete run. Each configuration has five runs per
load level. Tables report arithmetic means and 95% normal-approximation
confidence intervals (`mean ± 1.96·s/√n`) for throughput. Percentiles are
computed within each run from monotonic-clock samples and then summarized as
run-level means. No hypothesis tests or significance claims were pre-registered
for this engineering benchmark, so none are reported.

The throughput sweep is monotonic with offered load because fixed model and
pipeline overhead is amortized over more packets; this is a systems observation,
not evidence of unbounded capacity. Zero observed drops applies only to the
three bounded synthetic levels in M5-001. Process peak RSS averaged roughly
231 MB and reached 238 MB, measured cumulatively with `ru_maxrss`; it is not a
per-component memory attribution.

The warm IF latency distribution was stable across five runs (p50 range
12.94–13.01 ms). Cold model-load p50 ranged 39.62–40.61 ms. API endpoint
variation and deception stop time are retained in the derived CSVs; no outlier
was silently discarded. A future live qualification must use packet-level
capture timestamps, kernel counters and independent namespace runs rather than
extrapolating these synthetic values.

The prior S8 action journal contains one non-pooled timing trace: 207.883 ms
`QUEUED→INSTALLING`, 15.207 ms `INSTALLING→ACTIVE`, and 7,913.937 ms
`ACTIVE→OBJECT_ABSENCE_VERIFIED`. Because this is one historical action and not
an M5 repetition set, no confidence interval or capacity statistic is reported
for it. Fresh M5-L2/L3/L4/L5 measurements remain pending authorization.
