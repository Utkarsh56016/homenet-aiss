# HomeNet-AiSS final report handoff

## Executive overview

Start with [EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md). The defensible result
is a laptop-native, bounded observation and engineering-response backend—not a
validated autonomous production defense system.

## Research context and scope

The project preserves the frozen RQ findings and B6-B2 NO-GO decision. The
operational 18-feature path is separately versioned and labelled
`LIVE_OPERATIONAL_V1`; it does not claim canonical 115-feature equivalence.
Use the existing B6-B2 dossier and final operational acceptance documents for
research provenance.

## Architecture and implementation

See [ARCHITECTURE.md](ARCHITECTURE.md). The key safety boundary is that the
FastAPI process and operational detector do not execute privileged commands.
The operator supervisor owns the child process; S8 workers/watchdogs remain
separate and require exact approvals.

## Technologies and environment

The verified laptop stack is Linux x86_64, Python 3.14.3, Scapy, scikit-learn,
FastAPI, SQLite, nftables/tc for previously approved disposable tests, and the
versioned operational Isolation Forest artifact. Exact runtime metadata and
artifact digest are in each benchmark/evidence manifest.

## Experimental setup and testing

Use [EXPERIMENT_MATRIX.md](EXPERIMENT_MATRIX.md),
[BENCHMARK_METHODOLOGY.md](BENCHMARK_METHODOLOGY.md), and
[ACCEPTANCE_MATRIX.md](ACCEPTANCE_MATRIX.md). Rootless P0 focused verification
completed with 172 passing scoped tests. One launcher safety case also passes;
three launcher cases reach the
historical frozen panel path and are blocked by the absent optional Torch
dependency; the full suite remains precisely classified as Torch-blocked
rather than suppressed.

## Results and figures

The benchmark package produces `samples.csv`, `summary.json`, API latency
percentiles and F12 telemetry-overhead plots from measured data only. Existing
BLOCK/RATE_LIMIT figures may be derived from their sealed evidence directories;
do not mix them with synthetic benchmark samples.

## Discussion and limitations

Use [LIMITATIONS.md](LIMITATIONS.md) verbatim as the minimum limitation list.
In particular, do not convert model loading into an effectiveness claim, and
do not convert a scoped disposable action into production containment.

The complete dependency-aware full-suite classification is in
[FULL_SUITE_RESULTS.md](FULL_SUITE_RESULTS.md). It records the isolated
CPU-only Torch rerun separately from the 172-test operational gate.

Dashboard-facing endpoint schemas and representative provenance states are in
[API_CONTRACTS.md](API_CONTRACTS.md).

## Reproducibility

Use the exact branch commit reported in the acceptance report, the sealed model
digest, the commands in [BENCHMARK_METHODOLOGY.md](BENCHMARK_METHODOLOGY.md),
and the P0 runbook. Preserve raw run directories and SHA256 manifests outside
Git when they contain host-specific information.

## Claim index and pending inputs

Use [CLAIM_EVIDENCE_INDEX.md](CLAIM_EVIDENCE_INDEX.md). Remaining report inputs
are final author metadata, durable copies of the raw benchmark/evidence
directories, any approved browser screenshots, and an independent held-out
operational evaluation if the team wants to make detector-performance claims.

