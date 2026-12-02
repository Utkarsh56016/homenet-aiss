# HomeNet-AiSS

> **Active engineering program (2026-12-03):** [Autonomous-defence status](docs/autonomy/README.md) · [A–G engineering roadmap](docs/autonomy/ROADMAP.md) · [GSD/experiment/parallel-work workflow](docs/autonomy/WORKFLOW.md) · [decision & gate ledger](docs/autonomy/DECISIONS_AND_GATES.md). This program is an **execution overlay** on the controlling research methodology, not a rewrite of frozen findings. Milestone A's supervised real Scapy capture passed a bounded 20-minute isolated-lab qualification (23 finalized sessions; operator-reported 69-file evidence manifest). B0's data/feasibility proposal is documentation-complete at `607d821f` and reviewed for feature-only rootless B1 engineering; training, live inference and autonomous enforcement remain NO-GO. Canonical live N-BaIoT inference and automatic containment remain NO-GO/NOT_AUTHORIZED. The original Jetson deployment target is not active for this x86 run.

**Current implementation lanes:** real passive monitoring in an owned namespace; frozen IF/AE and contextual P0/P1/P2 on approved **offline** fixtures; read-only dashboard/SQLite; separately qualified disposable nftables mechanism. **Not** yet an integrated live packet->ML->automatic response platform. No changes to host Wi-Fi/WARP/Docker/libvirt without an explicitly reviewed permission/safety scope.

HomeNet-AiSS is a research prototype for anomaly detection and contextual IoT response. Two accepted engineering lanes are intentionally separate: (1) real, supervised passive observation inside an isolated x86 lab and (2) frozen device-specific Isolation Forest and autoencoder scoring of **offline N-BaIoT fixture vectors**, with detector agreement, contextual policies and **simulated** action receipts. Live packets do not feed these frozen models; actual policy-triggered enforcement is not authorized.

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
