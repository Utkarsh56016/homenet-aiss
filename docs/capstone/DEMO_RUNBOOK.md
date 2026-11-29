# Current offline demo instructions — 2026-11-29

Use a trusted checkout with the manifest, fixture and hash-verified frozen artifacts. See the root README for recovery. The tested non-editable wheel requires `HOMENET_AISS_RESOURCE_ROOT` pointing at that checkout; install with the x86 Python 3.14 scikit-learn constraint in `docs/capstone/demo-constraints-py314-x86.txt`. This constraint is not a complete lock and does not establish Jetson support.

```sh
export HOMENET_AISS_RESOURCE_ROOT=/absolute/path/to/trusted/checkout
homenet-aiss-api --host 127.0.0.1 --port 8000 --db-path /tmp/homenet-demo.sqlite3
```

Open `http://127.0.0.1:8000/` and run the Danmini row 0 replay. The policy simulation is hypothetical and separately stored; all responses are simulated. Query stage and failure history as documented below. No anomalous inference, live detector bridge or network enforcement is claimed.

## Earlier runbook details

# Offline demo runbook

From a trusted checkout with the original compatible Python environment and the externally archived frozen files, install `python -m pip install -e '.[dev]'`. Recover the Danmini seed-42 artifacts as described in the root README, then run:

```sh
python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --limit 1
homenet-aiss-api --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/, select **Run demo decision**, choose row 0 and a context preset, and run evaluation. The input is `FIXTURE-DEMO-DANMINI-10-20260818:row:0` and is bound to Danmini; it is offline validation-derived data. Inspect both scores and thresholds, agreement, V/D and P0/P1/P2. The generated receipt is simulated and attached to the persisted decision. Restarting with the same SQLite path retains history. The fixture has no verified anomalous case; do not present any of its ten rows as an attack.

The service defaults to loopback and offline simulation. It does not connect captured traffic to the model or apply firewall rules. See `SYSTEM_STATUS.md` and `KNOWN_LIMITATIONS.md` before presenting.

## Policy-only comparison and stage history

Select **POLICY SIMULATION** for a fixed hypothetical IF=1, AE=0, V=1, D=1 comparison. It displays P0 BLOCK_CONTAIN, P1 BLOCK_CONTAIN, P2 RATE_LIMIT; no model scores, model inference, persisted event, or network enforcement are involved. For a real offline replay, query `/v1/stages?correlation_id=<event_id>` for six separately identified completion records. Old events have no generated stage history.

For a non-editable wheel, set `HOMENET_AISS_RESOURCE_ROOT` to the trusted checkout containing frozen contracts, fixture and recovered artifacts. For the tested x86 Python 3.14 environment, `docs/capstone/demo-constraints-py314-x86.txt` constrains scikit-learn to 1.9.0; this is not a complete lock or hardware qualification.

## Durable hypothetical simulation and failures

The dashboard policy button stores a hypothetical simulation separately from real inference. The API also accepts `POST /v1/demo/policy-simulation` with `persist: true` and an optional `idempotency_key`; an identical retry returns the same record, while reuse with different inputs is rejected. `GET /v1/demo/policy-simulations` and `GET /v1/failures` support `correlation_id`, `limit` and `offset`. Failure responses for decision requests include `X-Correlation-ID` and `X-Failure-Recorded`; `false` means storage was unavailable and no durable failure record is promised.

For example, an observed benign decision was `HN-AISS-DEMO-20261129123727-a1d33d07`; an observed invalid-request failure was `HN-AISS-INVALID-e6f28bc828c04ed49883579cc5563405`. These examples were created in a temporary demo database, not research evidence. New runs generate different IDs. The six-stage history represents a committed successful decision; failure records are separate and identify the last in-memory confirmed stage.
