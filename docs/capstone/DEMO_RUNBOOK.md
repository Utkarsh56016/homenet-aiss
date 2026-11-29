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
