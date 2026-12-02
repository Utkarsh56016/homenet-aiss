# Milestone B0 prospective experiments and B1 implementation plan

**Review status** — Proposed. No data collection, training, threshold
selection, scoring, or live integration was performed in B0.

## Experimental protocol proposal

**Question.** For two explicitly enrolled lab endpoints under the owned
ICMP capture scope, can a separately trained model detect an independently
scheduled, benign protocol-preserving traffic deviation while meeting a
measured false-alert budget? This experiment measures novelty on an owned
laptop testbed. It provides no malware, physical IoT or production claim.

| Dataset role | Source and collection design | Use |
| --- | --- | --- |
| Legacy evidence | Sealed Milestone A/S9, V1/V2 and governed N-BaIoT features. | Provenance, known failure modes and engineering fixtures where permitted. Never relabel old evidence as new benign, anomaly or independent test. N-BaIoT remains a distinct offline benchmark. |
| Clock/parser oracle | New authorized same-tap PCAP plus independent capture coverage and packet counters. Include repeat captures, both directions, timestamp ties and deliberate fixture boundary cases. | Independently extract packet ordinal, integer timestamp, full length, endpoint attribution and ordered eligible windows. No model selection. |
| Trusted benign train | New full-factorial request interval × payload size under the fixed approved BPF, with sender and receiver role blocks, steady periods, quiet intervals and ordinary duty-cycle transitions. | Train-only scaling and model fit. Freeze episode and benign-attestation rules first. |
| Dev and calibration | Fresh and disjoint independently collected runs of the same planned factor levels. Add plausible held-out development factor combinations, startup, rotation and ordinary benign variability. Reserve separate model-selection and benign calibration groups. | Select one candidate on development; fit threshold on independent calibration only. Measure coverage/exclusion reasons. |
| Held-out benign | New capture days/trials and predeclared coverage of approved factor cells and legitimate combinations absent from train. Deliberately include benign near-boundary behavior. | One frozen evaluation. Evaluate false flags across cells, including covariate shift and low-support regimes. |
| Held-out controlled deviations | New approved, bounded benign changes in timing, direction mix or packet-size distribution, in a different predeclared schedule from development and V1. Preserve matched normal periods from separate runs. | Evaluate independently scheduled scenario/episode detection and misses. This is neither malicious traffic nor proof of attack detection. |
| Resources and faults | Sanitized new offline replay with controlled metadata rates, loops in separate test generations, idle and bursts, interruptions, file limits and restart. Any live probe requires separate operator approval. | Engineering sizing, queue and lag limits, integrity and recovery. No statistical reuse across split roles. |

Collect rate and size independently and randomize order within blocks.
Log the exogenous schedule, actual capture coverage, sent/received
controls, observation and kernel counters, gap boundaries and topology.
Ground truth comes from the independently recorded operator schedule, not
the evaluated scores. Define ambiguous labels and guards around schedule
transitions in advance. For every binding record enrollment duration,
combinations, exposure, exclusions and event/window counts.

Group splits by entire run and acquisition block/day, including all
devices and counterpart records from the same frames. The same
session, overlapping time interval, capture parent, replay, derived variant,
or duplicated sequence cannot cross roles. Check SHA-256 and record identity,
and look for repackaged duplicates with packet/accession fingerprints.
Never put records from the two endpoints of one session into separate
splits. Any device-holdout claim needs independently enrolled devices
and a separate cross-device generalization protocol. Freeze the vector,
preprocessing, algorithms, seed, threshold rule, quality masks, alert
episode rule, scoring budgets, dataset lineage, runtime and exact commit
before final test access. Bound trusted model loading to independently
verified artifact paths and checksums. No untrusted pickle.

### Model comparison, metrics and accuracy gate

- Compare a per-binding robust count baseline (deviation of count from
  benign training median divided by a predeclared, positive scale floor),
  train-only StandardScaler plus 5-nearest-neighbor mean Euclidean
  distance, and a single-threaded 100-tree Isolation Forest (fixed seed
  42, score `-score_samples`). For the count baseline, use
  `abs(count - median) / max(MAD, 1)`, in packets per bin. KNN requires
  at least five eligible training rows and a bounded training index.
  Select one endpoint-specific recipe on development using false-alert
  and detection tradeoffs fixed before access. Always retain the simple
  baseline for comparison. An autoencoder is deferred pending adequate
  data and evidence that added complexity helps.
- Candidate calibration uses the benign calibration 95th percentile
  with the `higher` rule and strict `score > threshold`. A
  constant, degenerate or sparse calibration distribution is NO-GO
  for that binding until a new approved development/calibration plan.
  The quantile is a candidate and does not guarantee an operational FPR.
  Fit no transforms on calibration or held-out data.
- Define an alert episode as consecutive flagged adjacent eligible bins
  in the same continuous segment and binding. Close at an unflagged bin
  or a gap. Report episode rate, alert-free eligible exposure, flagged
  benign windows / eligible benign windows, precision and recall
  and PR-AUC with prevalence and denominators, episode recall and time
  to first eligible alert. Report misses, session-any-alert probability,
  excluded-by-reason mix, and coverage. A fully excluded labeled anomaly
  episode counts as missed for primary episode recall and is reported
  separately. Include per-device and per-cell counts and grouped
  confidence intervals. Avoid treating adjacent windows as independent.
- **Proposed qualification numbers for review** per approved binding
  and frozen model include at least 30 independently scheduled
  one-hour benign test runs and 30 independently scheduled
  test deviation runs, collected across multiple acquisition blocks.
  Include all prescheduled labeled runs in the final accounting even
  if exclusions prevent scoring. Require at least 90% coverage of
  schedule-labeled active bins in nominal operation, observed benign
  episode rate at most 0.25 per eligible device-hour, one-sided 95%
  upper bound at most 10% for benign session-any-alert probability,
  and anomaly episode recall at least 80% with one-sided 95% lower
  bound at least 60%. Use exact binomial intervals only for independent
  exposure groups, and grouped analysis where block dependence exists.
  For example, 30 independent benign runs with zero affected runs give
  an exact upper bound of about 9.5%. Increase independent sample size
  when dependence, exclusions or stratification make the bounds
  inconclusive. These proposed operating budgets are governance choices,
  not thresholds for current models. Inadequate data or any failed gate
  keeps operational detection NO-GO. No change to a criterion after
  final held-out results. A revised proposal requires fresh held-out data.

### System measurements and proposed gate

Measure baseline B5 and the proposed reader separately on the exact x86_64
laptop under idle, low sustained, burst, rotation, full spool and restarts.
Predeclare offered, supported and overload rates after a development-only
calibration. Report offered packets/s, socket/kernel and B5 loss
separately, rejected inputs, coverage time, queue occupancy/high-water,
feature and score turnaround, segment close-to-result latency, event
end-to-result latency, CPU per stage/core, RSS/PSS and service memory,
on-disk growth, and recovery time. Preserve p50/p95/p99, maxima, duration,
units and sample counts. Report rotation gaps and suspend or clock steps
rather than removing them from the report. Do not reuse RQ4 metrics as
measurements of this new pipeline.

Proposed B2 budgets for a reviewed nominal envelope include zero unexplained
record loss or duplicate windows, at least 90% coverage as above, full
recovery or explicit abstention, p95 at most 2 s from sealed segment to
result, and p95 at most 70 s from event-window end to result with
nominal 60 s segments. Cap the derived stage to 128 MiB RSS in this
small pilot and its on-disk budget to 128 MiB including sidecars.
No admitted workload can exceed configured queues or map limits.
Overload deliberately marks affected input/exposure as invalid and
must not block or crash B5. Resource limits and timing targets need
operator review and measurement before any performance claim.

## B1 implementation plan

B1 is proposed for a separate explicit decision. Stage only observation,
validation, aggregation and evidence plumbing. A future separately approved
change can acquire data or score shadow results. These module names are
proposals within `src/homenet_aiss/lab_live/`.

| Order | Boundary | Output and verification |
| --- | --- | --- |
| 1 | `b1_contract.py` — versioned event, coverage receipt and binding types, identifiers and hashes | Fixtures signed off independently. Check rejected clock domains, schema substitutions, mismatched link types, hashes and filter/scope or device drift. |
| 2 | `b1_replay.py` — pure PCAP-to-events normalization, bounded receipt reader | Capture is a fixture/replay capability. Exact integer conversion, minimum and maximum length checks, full-file origin and clocks. Independent fixtures compare IDs, directions and event timestamps. |
| 3 | `b1_windows.py` — bounded ordering, eligibility and deterministic feature aggregation | Compare identities, memberships and integer primitives exactly against hand-calculated independent windows. Compare final float serialization exactly where division/normalization is specified. No production code as its own oracle. |
| 4 | `b1_store.py` — atomic cursor/result/exclusion writer in a dedicated store | Crash before/after commit, disk limit, delayed or missing input, replay and conflicting hash. A replay CLI can expose feature-only reports after review. Existing B5 logger, APIs, DBs and V1/V2 remain separate. |

### Negative tests and stage decisions

| Gate | Require before proceeding | Failure decision |
| --- | --- | --- |
| **B0 review** | Document evidence limits, design, experiment, risks and exact proposed B1 scope. | Treat unknown compatibility and live metrics as unresolved. |
| **B1 rootless engineering** | Deterministic replay and independent golden fixtures, exact bin boundaries, same timestamp with distinct sequence, reversed order within and beyond lateness budget, wrong clock/domain, duplicate with differing content, missing/null fields, truncated or unsupported frames, spoofed or unbound devices, unknown/non-ICMP records, empty bins vs gaps, rotation/restart and clock reset, crash atomicity, writer overflow, DB cap and source-immutability checks. No model or worker side effects. | Stop on silent acceptance, wrong attribution, leakage, unbounded state or integrity conflict. |
| **B2 controlled source and experiments** | Separate operator authorization, PCAP/event-time and window parity, declared coverage and timestamp origin, known kernel/queue accounting, prospective freeze, independent held-out quality and resource bounds. | Preserve runs as inconclusive or negative. No scoring connection to a live source until reviewed. |
| **B3 shadow-only integration** | Explicit sign-off on eligible devices and frozen artifact IDs, source-labelled no-action output, bounded restart/persistence, end-to-end replay of the same evidence, trusted provenance. | Disable or abstain on drift/unknown inputs. Leave canonical and enforcement gates untouched. |
| **Canonical or actuation** | Separate scientific oracle and device-model parity for canonical path. Independent operator authorization and qualification for any S8 path. | Both are NO-GO under B0. |

This proposal takes split-role discipline from the existing
[leakage contract](../../research/contracts/split-leakage-contract.json)
and keeps the governed [evaluation protocol](../../research/evaluation/evaluation-protocol.md)
and [RQ4 evaluation contract](../../research/contracts/rq4-systems-evaluation-contract.json)
separate from the new lab results.
