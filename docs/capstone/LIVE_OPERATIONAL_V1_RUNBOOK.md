# LIVE_OPERATIONAL_V1 engineering runbook

This runbook is for the separately governed operational detector track. It is
not an N-BaIoT compatibility qualification and it does not authorize S8
firewall enforcement. B6-B2 remains `NO-GO`; the production worker remains
inactive.

## Rootless replay rehearsal

From a clean checkout, create an isolated environment and install the pinned
lockfile. The rehearsal uses `PacketMetadata` fixtures and never opens a raw
socket:

```bash
python -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.lock
PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_operational_v1.py
```

The operational feature schema is
`LIVE_OPERATIONAL_V1_FEATURES_2026-12-04`. It is a bounded, five-second,
event-time flow/window schema built only from B5 metadata. B5 currently stamps
metadata at application observation time, so the timestamp origin is explicitly
`B5_APPLICATION_OBSERVATION_UTC`; this is not a kernel capture timestamp.

To exercise the API feed with an isolated database:

```bash
HOMENET_AISS_RUNTIME_DIR="$PWD/runtime_data/operator" \
HOMENET_AISS_DB_PATH="$PWD/runtime_data/operator/offline.sqlite3" \
PYTHONPATH=src .venv/bin/python -m homenet_aiss.service.cli --host 127.0.0.1 --port 8000
curl --fail http://127.0.0.1:8000/v1/operational/health
curl --fail 'http://127.0.0.1:8000/v1/operational/events?limit=50'
```

Only records with `source_label=LIVE_PACKET_OBSERVATION`,
`inference_mode=LIVE_OPERATIONAL_V1`, `action_mode=SIMULATED_OFFLINE`, and
`enforcement_status=NOT_AUTHORIZED` belong in this feed. The dashboard status
line is informational and does not start a collector.

For a separately reviewed, non-privileged integration harness, an application
may pass `metadata_callback=operational_runtime.submit` to the existing
`LiveSniffer`. The callback is optional and defaults to `None`, so B5 JSONL
format and accepted capture behavior remain unchanged. This callback path is
not a live qualification or authorization to open a raw socket.

The bounded runtime lifecycle is available through the Torch-free entrypoint:

```bash
homenet-aiss-operational preflight --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational replay --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational health --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational events --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational logs --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational shutdown --db runtime_data/operator/operational.sqlite3
```

For the read-only FastAPI console use
`homenet-aiss-operational-api`; it binds loopback only and reports
`collector_state=NOT_RUNNING` until a separately reviewed runtime is supplied.
The exact disposable topology, preflight, watchdog, and authorization template
are in `docs/capstone/LIVE_OPERATIONAL_V1_R3_PACKAGE.md`.

For a rootless qualification rehearsal, construct a
`QualificationSession`/`QualificationBridge`, pass
`bridge.on_enqueue`, `bridge.on_metadata`, and `bridge.on_queue_drop` to the
optional B5 observer hooks, then call `request_stop()` and `finalize()` into a
new evidence directory. The resulting JSON is sealed atomically and will be
`INCONCLUSIVE` while capture-time timestamps or kernel counters are `UNKNOWN`.

## Required operator review before any live-source work

No live command is approved by this document. A future R2/R3 review must pin a
capture executable and library hash, the owned namespace/interface, BPF filter,
maximum duration, disk/queue limits, and an independently sealed receipt. It
must establish packet-capture timestamps, kernel loss support, process identity,
and restart/cleanup behavior on the actual laptop. Unsupported capabilities are
`UNKNOWN`, not inferred.

The following are intentionally blocked in this increment:

* raw/privileged capture, namespace creation, packet generation, and firewall
  changes;
* feeding operational vectors to the frozen 115-feature IF/AE artifacts;
* automatic S8 action dispatch or host-network fallback;
* tuning thresholds on held-out research data.

## Stop and recovery

For the rootless API rehearsal, stop the foreground process with `Ctrl-C`, then
verify that only the operator runtime directory changed. If a process dies,
re-run the health endpoint after restart and inspect the SQLite WAL files. A
future live qualification must define an external watchdog and an emergency
rollback before receiving authorization; this runbook does not provide that
authorization.
