# Offline demo runbook

From a trusted checkout with the original compatible Python environment and the externally archived frozen files, install `python -m pip install -e '.[dev]'`. Recover the Danmini seed-42 artifacts as described in the root README, then run:

```sh
python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --limit 1
homenet-aiss-api --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/, select **Run demo decision**, choose row 0 and a context preset, and run evaluation. The input is `FIXTURE-DEMO-DANMINI-10-20260818:row:0` and is bound to Danmini; it is offline validation-derived data. Inspect both scores and thresholds, agreement, V/D and P0/P1/P2. The generated receipt is simulated and attached to the persisted decision. Restarting with the same SQLite path retains history. The fixture has no verified anomalous case; do not present any of its ten rows as an attack.

The service defaults to loopback and offline simulation. It does not connect captured traffic to the model or apply firewall rules. See `SYSTEM_STATUS.md` and `KNOWN_LIMITATIONS.md` before presenting.
