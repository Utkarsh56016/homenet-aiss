# HomeNet-AiSS

> **CURRENT STATUS — 2026-12-05:** PR #18 merged M0–M5 engineering and the M6 Phase 0 audit into `main` at `a48c0d14dc0f039fa5f0df595762d0c88ccd0457`. M0–M5 is `PASS_SCOPED_WITH_L3_INCONCLUSIVE`; M6 dual-mode dashboard development is owner-approved on `feat/m6-dashboard` but not accepted. B6-B2 is NO-GO, RQ3 deferred, detector effectiveness/automatic containment NOT_VALIDATED, and production enforcement NOT_AUTHORIZED. See [current control status](docs/capstone/CURRENT_CONTROL_STATUS_20261205.md). Older milestones below are historical snapshots.

HomeNet-AiSS is a research prototype for anomaly detection and contextual IoT response. Its supported demonstration is offline: frozen device-specific Isolation Forest and autoencoder models score N-BaIoT feature vectors, compare detector agreement, and evaluate policies using binary context. Actions are simulated; no live network enforcement is implied.

## Implementation modes and documentation

| Mode | Implementation | What it demonstrates | Boundary |
|---|---|---|---|
| Frozen offline research/demo | `src/homenet_aiss/service/api.py` and the N-BaIoT 115-feature IF/AE artifacts | Reproducible offline scoring and hypothetical P0/P1/P2 decision comparisons | No live packet inference or enforcement |
| Operational laptop backend | `src/homenet_aiss/service/operational_api.py`, `src/homenet_aiss/operational_v1/` | Bounded 18-feature observation/scoring, runtime telemetry, state, ledger and read-only APIs | Effectiveness not validated; actions normally simulated/not authorized |
| Isolated laboratory action layer | `src/homenet_aiss/executor/` and `src/homenet_aiss/deception/` | Previously approved scoped BLOCK, DNAT/deception, watchdog/crash recovery experiments | Not a production or autonomously triggered protection service |
| M6 dashboard | `docs/capstone/m6/` and development branch `feat/m6-dashboard` | Owner-approved lightweight dual-mode operational/research dashboard, work underway | Pending implementation tests and owner acceptance |

**Start reading:** [current status](docs/capstone/CURRENT_CONTROL_STATUS_20261205.md) → [control index](docs/capstone/CONTROL_REPO_INDEX.md) → [architecture](docs/capstone/final-report/ARCHITECTURE.md) → [acceptance matrix](docs/capstone/final-report/ACCEPTANCE_MATRIX.md) → [limitations](docs/capstone/final-report/LIMITATIONS.md). For reproducible research outcomes, consult the approved `research/gates/` and `research/results/` rather than treating demo traces as scientific results.

**Operational setup:** Follow [live operational runbook](docs/capstone/LIVE_OPERATIONAL_V1_RUNBOOK.md) and [M1/M2 operator runbook](docs/capstone/M1_M2_OPERATOR_RUNBOOK.md). Do not start passive capture, network namespaces or the S8 worker without the exact reviewed authorization. The operational and offline FastAPI applications are separate; consult the [M6 API matrix](docs/capstone/m6/M6_API_CONTRACT_MATRIX.md) rather than assuming they share routes.

**Reporting and experiments:** [Complete report handoff](docs/capstone/final-report/HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md), [M5 acceptance](docs/capstone/m5/M5_FINAL_ACCEPTANCE.md), [claim-evidence index](docs/capstone/final-report/CLAIM_EVIDENCE_INDEX.md), and [research manuscript evidence](research/manuscript-evidence/). Raw evidence remains immutable and independently tracked; missing governed artifacts must not be fabricated or silently replaced.

**Engineering verification:** Scoped regression results and full-suite limitations appear in [the GitHub alignment record](docs/capstone/GITHUB_ALIGNMENT_AND_PRE_M6_BASELINE_20261205.md) and [current control status](docs/capstone/CURRENT_CONTROL_STATUS_20261205.md). A test failure caused by missing historical models is still a failure; do not report the full suite as green.

## Setup

Use a supported Python environment (project metadata requires Python 3.10 or newer) and install dependencies using `python -m pip install -e '.[dev]'`. Dependency availability depends on platform; the project has not established a compatible stack for every Jetson/JetPack version. Run `python -m pytest` for the test suite. Some research tests require locally provisioned artifacts and datasets.

Frozen model files are intentionally excluded from Git. To recover them, obtain a trusted copy of `experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001/` from the original experiment archive, preserve its directory structure, and place it at the same path in this checkout. The tracked `research/contracts/track-a-freeze-manifest.json` records hashes; the runtime verifies the required preprocessor, Isolation Forest and autoencoder checkpoint against this manifest before loading. Use only a trusted archive: these serialized model files are executable deserialization inputs. Missing or mismatched files cause an error. Do not train substitutes or relabel new artifacts as frozen results.

With matching artifacts installed, run:

```sh
python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --limit 2
homenet-aiss-api --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/` for the offline console. See [demo runtime](docs/demo-runtime.md), [service](docs/application-service.md), [web console](docs/web-console.md), and [live ingestion](docs/LIVE_INGESTION_RUNBOOK.md). Live packet capture is separate from inference. A validated live 115-feature adapter is not available; the B6-B2 research gate remains closed. RQ3 adaptation and physical Jetson benchmarking remain deferred. See the [implementation audit](docs/capstone/CURRENT_IMPLEMENTATION_AUDIT.md) for evidence and limitations.

To recover one device and seed from a trusted extracted `attempt_001` directory without deserializing it:

```sh
python -m homenet_aiss.demo.recover_artifacts /path/to/trusted/attempt_001 --device Danmini_Doorbell --seed 42
```

The command verifies the frozen manifest and each source file against its SHA-256, refuses to overwrite a different existing destination, and copies only the three required files. Re-run it for other approved devices/seeds. A hash establishes identity against the tracked manifest, not the trustworthiness of pickle files or the manifest's origin; use a trusted repository and archive. Model loading occurs only when the demo runs.

The service requires a trusted checkout containing contracts, fixtures, and recovered model artifacts. For a non-editable wheel set `HOMENET_AISS_RESOURCE_ROOT` to that checkout; the wheel contains the static console files. Frozen scikit-learn pickle compatibility depends on the original library version; the local model reports scikit-learn 1.9.0, while a fresh unconstrained resolution selected 1.9.1 and warned about version incompatibility. Match the original recorded environment before relying on results.
