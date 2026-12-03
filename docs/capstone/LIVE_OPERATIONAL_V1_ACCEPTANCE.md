# LIVE_OPERATIONAL_V1 acceptance report

## Scope

Commit `LIVE_OPERATIONAL_V1` introduces a separate bounded feature schema,
operational Isolation Forest baseline, event store, callback seam, API feed,
dashboard status, and rootless fixture CLI. It does not modify frozen model
artifacts, frozen thresholds, B6-B2 findings, or S8 code paths.

## Gate matrix

| Gate | Decision | Evidence |
| --- | --- | --- |
| Operational schema and bounded aggregation | PASS | `tests/test_operational_v1.py` |
| Deterministic feature vectors and explicit uncertainty | PASS | ten rootless tests |
| Detector fit/scoring and provenance | PASS | detector provenance test + fixture CLI |
| Durable/idempotent operational history | PASS | store/pipeline test |
| B5 regression | PASS | `tests/test_live_ingestion.py`: 31 passed |
| Offline frozen 115-feature behavior | PRESERVED | existing decision service unchanged |
| API/dashboard operational feed | CODE_COMPLETE, LOCAL TEST BLOCKED | local environment lacks Torch dependency imported by existing API service; gated test is skipped |
| LIVE_SOURCE_QUALIFICATION | PENDING | no live capture executed; timestamp origin is application observation |
| B6-B2 canonical compatibility | NO-GO | prior signed qualification remains authoritative |
| S8 enforcement | NOT_AUTHORIZED | no worker/action dispatch or networking performed |

## Commands

```bash
PYTHONPATH=src .venv/bin/pytest -q tests/test_operational_v1.py tests/test_live_ingestion.py
# 41 passed
PYTHONPATH=src .venv/bin/python -m homenet_aiss.operational_v1.cli --db /tmp/ops.sqlite3
# LIVE_OPERATIONAL_V1 fixture records=1 ... action_mode=SIMULATED_OFFLINE enforcement_status=NOT_AUTHORIZED
python -m py_compile src/homenet_aiss/operational_v1/*.py tests/test_operational_v1*.py
git diff --check
```

The API test is dependency-gated with `pytest.importorskip("torch")` because
the existing frozen-model service imports Torch at module load. This is an
environment provisioning limitation, not evidence of a live qualification.

## Remaining blockers

An operator must separately review and authorize a real capture source,
capture-time timestamp provenance, kernel loss counters, benign/held-out data,
model artifact sealing, owned-lab topology, external expiry/watchdog, and S8
rollback before any live action. Until then all operational records remain
engineering/demo records and all actions remain simulated/unavailable.
