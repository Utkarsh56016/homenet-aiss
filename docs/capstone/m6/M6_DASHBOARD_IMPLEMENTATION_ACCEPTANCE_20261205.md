# M6 Dashboard Implementation Acceptance

Status: `ENGINEERING_READY_FOR_DASHBOARD_HANDOFF`

Implementation commit: `6ad41d4` (superseded only if this report is amended at ship).

This increment delivers the read-only M6 operator console on the `feat/m6-dashboard`
branch. It does not enable live packet inference, kernel enforcement, S8 actions,
or any privileged networking operation.

## Product boundary

The console is a local, source-labelled evidence viewer for two supported modes:

- `OFFLINE_DEMO` / `SIMULATED_OFFLINE`: governed fixture inference and policy simulation.
- `LIVE_PACKET_OBSERVATION`: only when an operational event was actually persisted
  with the validated live source label.

Experimental shadow output remains `SHADOW_NO_ACTION`; enforcement remains
`NOT_AUTHORIZED`. The UI never submits an action, starts a worker, or invokes a
firewall route.

## Implemented surface

- Overview: service state, retained event count, latest decision, source boundary,
  timeline and recent activity.
- Network monitoring: current counters and an explicit unsupported-history state;
  no fabricated historical telemetry.
- Detection and policy: model/provenance state, decision inspector and policy
  boundary.
- Action lifecycle: read-only lifecycle table and unavailable enforcement state.
- Deception evidence: provider health/session/evidence view with safe stopped state.
- Event explorer: bounded source/action/status filters and detail panel.
- Offline research demo: existing governed fixture, stage history, lab shadow and
  policy-simulation workflows preserved.

The frontend uses safe DOM construction (`textContent`/DOM nodes), visibility-aware
3-second polling, hash-addressable views, keyboard focus styles, and responsive
layouts at desktop, tablet and mobile widths. The visual system follows the M6
owner decisions: graphite neutral ramp, restrained yellow signal accent, 4px
spacing rhythm, no gradients/glows/emoji, and explicit `UNKNOWN`/empty states.

## Provenance repair

`GET /v1/operational/events` and the new detail route
`GET /v1/operational/events/{event_id}` derive provenance from the validated source
label on the server. Client-supplied or stored `source_provenance` fields cannot
upgrade an offline replay to live observation. Unknown labels remain `UNKNOWN`.
Both APIs provide bounded source-label/provenance filtering. Offline mode now also
exposes read-only deception health/evidence routes so the console does not turn a
missing endpoint into an ambiguous operational state.

## Verification

Trusted artifact root used for tests (outside the repository):
`/home/mishaz/Documents/homenet-aiss`.

Focused and integration regression command:

```text
HOMENET_AISS_RESOURCE_ROOT=/home/mishaz/Documents/homenet-aiss \
PYTHONPATH=src:. .venv/bin/pytest -q \
  tests/test_web_console.py tests/test_operational_v1_api.py \
  tests/test_service_and_api.py tests/test_operator_service.py \
  tests/test_demo_runtime.py tests/test_demo_fixture_loader.py \
  tests/test_operational_v1.py --disable-warnings
```

Result: `102 passed` (the trusted model artifact is intentionally external and
not copied into Git).

Additional checks:

- `node --check src/homenet_aiss/service/static/app.js` — passed.
- Playwright browser probe against a local service — passed at 1440, 1280, 1024,
  768 and 390 pixel widths; zero console errors; zero missing API requests; no
  horizontal overflow. Evidence: `/home/mishaz/HN-AISS-M6-BROWSER-20261205-023400/`.
- Provenance regression tests cover tampered replay metadata and unrecognized
  source labels.
- `git diff --check` — passed.

Without the external trusted artifact root, two pre-existing launcher tests fail
because `experiments/track_a/.../preprocessor.joblib` is intentionally ignored;
no artifact was regenerated or committed.

## Evidence and limitations

The browser evidence directory is outside Git and is preserved as local handoff
evidence. No manuscript files, sealed S9/Milestone A evidence, frozen models,
thresholds or research findings were changed. No privileged operations were run.

The console does not claim detector effectiveness, live-source qualification,
autonomous containment, historical metric availability, or production readiness.
Those remain gated by the existing research and operational contracts.

The implementation is ready for the next dashboard review and for a separately
authorized live-source workstream; it is not an authorization to begin that work.

## M6.1 chart increment

The supervised operational service now samples counters and gauges once per
service-loop interval into a bounded SQLite `MetricHistoryStore` (20,000 rows by
default). `GET /v1/operational/metrics/history` returns source/session-bound
samples and derives submitted/processed/application-drop rates only across
valid elapsed intervals. Counter rollover, restart and source changes are
represented as gaps. Kernel drops, when unsupported, remain `UNKNOWN`.

The dashboard adds packet throughput, queue depth/high-water, loss summaries,
latency percentile, operational score/threshold, categorical risk and
source-separated action charts. Native SVG keeps the client lightweight and
tooltips expose real timestamps/units. Empty, idle, mixed-source and unknown
states remain explicit. The offline application returns an unavailable history
rather than inventing samples.
