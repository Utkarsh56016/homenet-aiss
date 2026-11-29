# Engineering test evidence

2026-11-29; baseline `951ced86f257eabc242fa7c738f1135a078e831c`, local x86 Linux, Python 3.14.10. These checks are not new research experiments.

- `.venv/bin/python -m pip install --no-deps --no-build-isolation -e .` succeeded in the existing environment; it does not verify dependency resolution.
- `.venv/bin/python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --limit 2` succeeded using locally present hash-checked frozen artifacts; both rows were normal and actions MONITOR, explicitly offline/simulated.
- `.venv/bin/python -m pytest -q tests/test_demo_runtime.py tests/test_demo_fixture_loader.py tests/test_service_and_api.py tests/test_web_console.py tests/test_live_ingestion.py tests/test_stream_stats_reference_parity.py tests/test_gsd_state_regression.py`: 88 passed, 12710 warnings, 7.36 s. Tests include simulated ingestion; this is not a live network capture.
- `.venv/bin/python -m pytest -q tests/test_rq4_analysis.py`: 7 passed after isolating generated test outputs under pytest temporary directories. No tracked RQ4 analysis diff remained afterward.
- `git archive $(git write-tree)` extracted the staged tree to a temporary directory; `pip install --no-deps --no-build-isolation --target <temp>/install <temp>` built and installed a wheel and imports of both model classes and the API succeeded using existing environment dependencies. This is not a fresh dependency installation or a CI run.
- In that archive, `ArtifactResolver(<temp>).resolve_device('Danmini_Doorbell')` raised the expected `ArtifactIntegrityError` for the missing preprocessor. Recovery from a copied artifact archive remains unverified.
- Initial `.venv/bin/python -m pytest -q` was interrupted: 247 passed, 2 failed, no final suite result. Both failures were formal host checks: the live kernel/Python/CUDA fingerprint differed from the authorized recorded host. Do not change the research contract to make them pass.

The initial full suite called `analyze_rq4` with its default output directory and rewrote tracked frozen analysis outputs. The two tracked JSON files had timestamp-only diffs and were restored to their pre-run Git bytes; other tracked files showed no diff. The two tests now explicitly use temporary output directories. The analysis function itself still accepts the frozen default output directory; avoid invoking it there. Existing manuscript edits were not altered.

The parity test also regenerated the accepted B6-B1 JSON with current host metadata; the tracked file was restored to its pre-run Git bytes and the test was changed to write only to pytest temporary storage. No historical finding was updated.

## 2026-11-29 dry-run increment

- `.venv/bin/python -m pytest -q tests/test_action_simulator.py tests/test_artifact_recovery.py tests/test_service_and_api.py tests/test_web_console.py tests/test_rq4_primary_runner.py::test_verify_execution_inputs_detects_tampered_manifest`: **37 passed**, 3634 warnings. The last test now modifies a temporary copy, not the frozen preflight manifest.
- Staged source archive plus trusted local attempt directory: recovery verified and copied the Danmini seed-42 preprocessor, forest, and AE files into an isolated checkout; running `python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --limit 1` produced normal IF 0.339593 / threshold 0.682872 and AE 0.000393 / threshold 0.285892.
- A new Python 3.14.10 virtual environment installed CPU PyTorch from the official CPU index, then resolved `.[dev]` dependencies from the package index. Non-editable installation failed to locate repository contracts. Editable installation succeeded and the benign replay ran, but scikit-learn warned that models serialized with 1.9.0 were loaded under 1.9.1. This is not proof of version compatibility; use the recorded original environment.
- Chrome against a loopback service and temporary SQLite database: row 0 replay displayed genuine detector outputs and a simulated receipt linked to its persisted event. The prior event survived service restart. The viewport widths 390, 768 and 1920 pixels had document widths 375, 753 and 1920 respectively; the history table scrolls inside its panel. Screenshots were inspected interactively but not saved as files. This is not full accessibility, failure-state, or cross-browser coverage.
- All ten existing approved Danmini fixture rows evaluated normal with agreement. No approved anomalous or disagreement scenario has been established.

The dataset resolver points to a locally available N-BaIoT extraction; the split contract assigns all attack CSVs to `ATTACK_FINAL_TEST` and prohibits final-test-based selection. No attack rows were inspected or selected for this demo.

## Dry-run closure verification

2026-11-29, local x86 Linux / Python 3.14.10; baseline `c45f2cc`.

- `.venv/bin/python -m pytest -q tests/test_capstone_running_service.py tests/test_service_and_api.py tests/test_web_console.py tests/test_demo_fixture_loader.py tests/test_action_simulator.py tests/test_artifact_recovery.py tests/test_b6a_feature_contract.py tests/test_stream_stats_reference_parity.py tests/test_gsd_state_regression.py tests/test_rq4_analysis.py tests/test_rq4_primary_runner.py::test_verify_execution_inputs_detects_tampered_manifest`: **73 passed**, 5451 warnings, 18.30 seconds. Includes a real service with temporary SQLite, restart, policy simulation, stage ordering/filtering, duplicate rejection and a transaction-failure trigger. No full suite was run.
- `pip wheel --no-deps --no-build-isolation`, installation into the separately resolved Python 3.14 virtual environment, and `pip install -c docs/capstone/demo-constraints-py314-x86.txt scikit-learn==1.9.0` succeeded. From `/tmp`, with `HOMENET_AISS_RESOURCE_ROOT` set to the trusted checkout, the installed wheel scored benign row 0: IF 0.339593 / 0.682872 and AE 0.000393 / 0.285892; health, root page and CSS each returned HTTP 200. This environment retained separately installed dependencies from the previous clean-resolution test; the constraint is not a complete lock.
- Chrome against loopback and temporary SQLite displayed the hypothetical policy simulation without scores or network enforcement. Viewports 390, 768 and 1920 pixels reported document widths 375, 753 and 1920. A screenshot was inspected but not saved; comprehensive browser evidence and failure paths are pending.
- No attack final-test input or synthetic OOD vector was generated, inspected or scored. The proposed synthetic protocol is awaiting review.
