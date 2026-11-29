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
