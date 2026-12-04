# Full-suite classification

The historical full suite was rerun in an isolated disposable Python 3.14
environment with `torch==2.15.0+cpu` and the existing release dependencies:

```text
475 passed, 41 failed, 156 warnings in 160.57s
```

No tests were deselected. The failures are blocked inputs/environment issues,
not failures of the new operational metrics path:

| Count | Class | Evidence |
|---:|---|---|
| 36 | Missing or integrity-invalid frozen research artifacts/workloads | Missing `research/workloads/arm64-portability/portability_fixture_100.npz`; missing `research/workloads/rq1-resource/workload_raw_Danmini_Doorbell.npz`; missing per-device preprocessor/AE artifacts; AE checksum mismatch for Danmini seed 1337; RQ4 workload manifest references absent files |
| 5 | Historical panel/launcher environment pin mismatch | `panel_cli` requires scikit-learn `1.9.0`; isolated environment has `1.9.1` |

The 36 artifact-dependent failures cover ARM64 portability (3), running-service
artifact checks (3), frozen evaluation/model loading (1 + 4), resource
benchmark workload/preflight cases (19), and RQ4 primary workload/preflight
cases (6). The five scikit-learn pin failures cover panel and launcher tests.
The exact test names and tracebacks are retained in the external run log
`/tmp/HN-AISS-full-suite-torch-20261204.txt`; this report does not turn them
into passes or silently skip them.

The separately scoped operational/action/capture regression gate remains
`172 passed` in the release environment. The base release environment without
Torch produced 22 collection errors; the isolated CPU-only Torch rerun proves
that collection can proceed, but does not supply the intentionally absent
research artifacts.
