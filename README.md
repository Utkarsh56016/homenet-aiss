# HomeNet-AiSS

> **Active capstone workflow (2026-12-01):** S1 laptop preflight has now been accepted; S2 is read-only isolated-topology design pending further gate review. See the [current checkpoint](docs/capstone/STATUS_REPORT_2026-12-01.md).  Laptop-only isolated-testbed validation is now operator-run and one inspection at a time. Read [hands-on validation protocol](docs/capstone/HANDS_ON_VALIDATION_PROTOCOL.md), [execution roadmap](docs/capstone/LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md), [S1 host inspection](docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md) and [current GSD state](.planning/STATE.md). Jetson hardware is removed from active deployment scope; offline demo is accepted, live inference remains gated. Never modify the existing Wi-Fi/WARP/Docker/libvirt network setup without reviewed authorization.
> **Current engineering direction (2026-12-04):** See [Control Repository Index](docs/capstone/CONTROL_REPO_INDEX.md) and [Remaining Vision Roadmap](docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md) before new work. M0 observability/evidence cleanup is **IN PROGRESS**, followed by paired Codex shots M1+M2, M3+M4, M5+M6. Final delivery is a **Linux laptop**, not Jetson. The body below documents the **historical frozen offline demonstration**; a separate 18-feature operational laptop runtime has been engineered and tested. It is NOT a validated autonomous defence/honeypot/adaptation release. See [current operational acceptance](docs/capstone/FINAL_P0_OPERATIONAL_ACCEPTANCE.md) and [report limitations](docs/capstone/final-report/LIMITATIONS.md).

HomeNet-AiSS is a research prototype for anomaly detection and contextual IoT response. Its supported demonstration is offline: frozen device-specific Isolation Forest and autoencoder models score N-BaIoT feature vectors, compare detector agreement, and evaluate policies using binary context. Actions are simulated; no live network enforcement is implied.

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
