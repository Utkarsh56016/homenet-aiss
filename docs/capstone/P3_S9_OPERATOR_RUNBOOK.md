# P3/S9 laptop demonstration

**Disposition** — The console uses the existing loopback FastAPI app. The final
same-run laptop acceptance is pending operator evidence. Run each step on the
Linux x86_64 laptop. Start with the read-only block. Keep the production worker
inactive throughout and leave the existing network and firewall configuration
in place.

## Discuss and plan

| Console view | Input | What to show |
| --- | --- | --- |
| B5 observations | Operator-selected capture JSONL | Session, processing timestamps, packet rows and final footer. An archive is labelled `ARCHIVED_CAPTURE`. |
| Frozen offline IF/AE | Governed Danmini N-BaIoT fixture | Actual IF/AE scores and thresholds, P0/P1/P2, six persisted stages and a `SIMULATED_OFFLINE` receipt. |
| Experimental V1/V2 shadow | Separate read-only SQLite stores | Recorded source, session and window, scores and hashes where present, and `SHADOW_NO_ACTION`. The reference rehearsal uses archived V2 `PCAP_REPLAY` records. |
| Containment | Reviewed R3-2C historical result | Disposable-only qualification passed. Production shows `NOT_AVAILABLE` and `NOT_AUTHORIZED`. |

The S8-0 fake executor and S8 planning journal are outside the demo path.
A plan or simulated receipt does not establish kernel activity. Canonical
live 115-feature compatibility remains NO-GO. The V1 burst miss and V2
held-out benign false alerts remain frozen negative findings.

## Execute

### 1. Read-only operator preflight

From the reviewed P3/S9 worktree, confirm the exact commit, clean status,
Linux x86_64, Python profile, and inactive worker. These commands do not
change the environment or start services. Stop if the commit is unexpected,
the worktree is dirty, a tool is missing, or the worker state is uncertain.

```bash
cd /home/mishaz/Documents/homenet-aiss-p3-s9
git rev-parse HEAD
git status --short
uname -srm
/home/mishaz/Documents/homenet-aiss/.venv/bin/python --version
systemctl show --property=ActiveState --value homenet-s8-worker.service
```

For fresh capture, separately review the current lab inode, interface,
addresses, veth peers, bridge ports, and lack of uplinks and default routes
against the [S3-B2 procedure](inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md#s3-b2-test-authorization--acceptance-contract)
and the [hands-on protocol](HANDS_ON_VALIDATION_PROTOCOL.md). Require the
already-owned sender, receiver, and observer topology. Stop if it differs.
This procedure leaves the topology in place.

### 2. Set up a new evidence directory and load independent sources

Run these commands as the ordinary user from the P3/S9 worktree. The
reference shadow input is an exact copy of archived, already-scored V2
results. It retains its original `PCAP_REPLAY` label and was not rescored or
used for tuning. Keep V1 unconfigured for this run.

```bash
umask 077
set -o pipefail
export HOMENET_AISS_RESOURCE_ROOT=/home/mishaz/Documents/homenet-aiss
export PYTHONPATH="$PWD/src"
export DEMO_PY=/home/mishaz/Documents/homenet-aiss/.venv/bin/python
S9_RUN="$(mktemp -d "$HOME/HN-AISS-P3-S9-XXXXXXXX")" || exit 1
export HOMENET_AISS_OBSERVER_ROOT="$S9_RUN"
export HOMENET_AISS_OBSERVER_FILE=capture.jsonl
export DEMO_DB="$HOMENET_AISS_OBSERVER_ROOT/events.sqlite3"
export HOMENET_AISS_LAB_V2_DB="$HOMENET_AISS_OBSERVER_ROOT/shadow-v2.sqlite3"
unset HOMENET_AISS_LAB_SHADOW_DB HOMENET_AISS_OBSERVER_ARCHIVED
V2_ARCHIVE="$HOME/HN-AISS-V2-BENIGN-20261202T112000Z-e7DzGb/benign-test-shadow-v2.sqlite3"
printf '%s  %s\n' 07014a456170c0cfef2bc1c7da517264ab44728161db43992ad5774230315e8b "$V2_ARCHIVE" |
  sha256sum --check --strict
```

Proceed only after the digest matches. Copy the store and preflight the
frozen artifacts and disposable SQLite database.

```bash
cp -- "$V2_ARCHIVE" "$HOMENET_AISS_LAB_V2_DB"
git rev-parse HEAD > "$HOMENET_AISS_OBSERVER_ROOT/code-commit.txt"
uname -srm > "$HOMENET_AISS_OBSERVER_ROOT/platform.txt"
"$DEMO_PY" -m homenet_aiss.service.panel_cli --check-only --db-path "$DEMO_DB" |
  tee "$HOMENET_AISS_OBSERVER_ROOT/panel-preflight.txt"
printf 'Run directory: %s\n' "$HOMENET_AISS_OBSERVER_ROOT"
```

Expect `Preflight passed` with the governed fixture and seed 42. Check the
command exit status under Bash `set -o pipefail`. Stop on a missing artifact
or hash failure. For **fresh B5 capture**, pre-create the output as the
dashboard user so the dashboard can read the appends.

```bash
( set -C; : > "$HOMENET_AISS_OBSERVER_ROOT/$HOMENET_AISS_OBSERVER_FILE" )
```

For an **archive-only rehearsal**, use the following in place of that
pre-creation block. Use a fresh evidence directory for either choice.

```bash
B5_ARCHIVE="$HOME/homenet-aiss-evidence/S3B2-20261201T191803Z-bWFcW5Kw/b5-fixed.jsonl"
printf '%s  %s\n' 4690d5d667cc78a64356f24de3df141b0c41969569e40fbbd2c2e94ce0d85e37 "$B5_ARCHIVE" |
  sha256sum --check --strict
```

After the archived digest matches, copy it to the run and set its origin.

```bash
cp -- "$B5_ARCHIVE" "$HOMENET_AISS_OBSERVER_ROOT/$HOMENET_AISS_OBSERVER_FILE"
export HOMENET_AISS_OBSERVER_ARCHIVED=1
```

### 3. Start the console and, if approved, the bounded observer

In the original shell, run the foreground console and open
`http://127.0.0.1:8000/`.

```bash
set -o pipefail
"$DEMO_PY" -m homenet_aiss.service.panel_cli --db-path "$DEMO_DB" 2>&1 |
  tee -a "$HOMENET_AISS_OBSERVER_ROOT/panel.log"
```

Only after the operator reviews and authorizes the fresh capture on the
existing isolated lab, run the following in a separate terminal. Set
`S9_RUN` to the exact directory printed by step 2. Keep the observer foreground.
This runs a bounded existing capture CLI. Use PID- and namespace-specific
review if it fails. Stop the collector with Ctrl+C if necessary and retain
any partial evidence.

```bash
set -o pipefail
S9_RUN='<exact printed run directory>'
sudo /usr/bin/ip netns exec hn-aiss-observer /usr/bin/timeout 75s /usr/bin/env \
  PYTHONPATH=/home/mishaz/Documents/homenet-aiss-p3-s9/src \
  HOMENET_AISS_RESOURCE_ROOT=/home/mishaz/Documents/homenet-aiss \
  /home/mishaz/Documents/homenet-aiss/.venv/bin/python -u -m homenet_aiss.ingestion.cli \
  --interface ha-o0 --duration 60 \
  --filter 'ip and icmp and host 10.250.42.10 and host 10.250.42.20' \
  --session-id "$(basename "$S9_RUN")-B5" --output "$S9_RUN/capture.jsonl" 2>&1 |
  tee "$S9_RUN/b5-console.log"
```

After collector readiness, the approved benign probe is three echo
requests each way through the owned endpoints. Use a separate terminal
with the same `S9_RUN` path. Preserve both outputs and stop on a nonzero
exit. Capture failure calls for a new reviewed attempt and a new directory.

```bash
set -o pipefail
S9_RUN='<exact printed run directory>'
sudo /usr/bin/ip netns exec hn-aiss-sender /usr/bin/ping -n -I ha-s0 -c 3 -W 1 10.250.42.20 |
  tee "$S9_RUN/sender-ping.log"
sudo /usr/bin/ip netns exec hn-aiss-receiver /usr/bin/ping -n -I ha-r0 -c 3 -W 1 10.250.42.10 |
  tee "$S9_RUN/receiver-ping.log"
```

### 4. Present and collect the evidence

1. Show the B5 session and packet metadata. For fresh acceptance, require
   12 same-run packet observations, six per direction, exactly one final
   `SESSION_STOP` with a timestamp, zero reported parser errors and queue
   drops, and `STOPPED` in the UI. Archive-only rehearsal shows earlier
   actual observations and leaves this fresh-capture gate pending.
2. Use **Run Demo Decision** with fixture row 0, seed 42, CTX_HIGH, and all
   policies. Record the event ID, IF/AE scores and thresholds, P0/P1/P2,
   simulated receipt and six correlated stages.
3. Show the V2 session and `PCAP_REPLAY` provenance. Keep `SHADOW_NO_ACTION`
   visible. Show the R3-2C historical run and `NOT_AVAILABLE · NOT_AUTHORIZED`
   for production. The qualification is [recorded separately](inspection/R3_2C_DISPOSABLE_KERNEL_ACCEPTANCE_2026-12-02.md).
4. In the evidence shell, export the API views and verify safe restart.
   Stop the panel with Ctrl+C, relaunch step 3 with the same environment
   and DB, and use GET only to check the event, six stages, observer session,
   shadow result and containment availability. Check that the decision count
   stays the same.

```bash
# Run in a second terminal with S9_RUN set to the printed run directory.
S9_RUN='<exact printed run directory>'
EVENT_ID='<offline event ID shown by the console>'
BASE=http://127.0.0.1:8000
save_views() (
  set -eC
  prefix="$1"
  for route in lab/observation lab/shadow lab/shadow-v2 lab/enforcement events; do
    curl --fail --silent --show-error "$BASE/v1/$route" > "$S9_RUN/$prefix${route//\//-}.json"
  done
  curl --fail --silent --show-error "$BASE/v1/events/$EVENT_ID" > "$S9_RUN/${prefix}decision.json"
  curl --fail --silent --show-error "$BASE/v1/stages?correlation_id=$EVENT_ID" > "$S9_RUN/${prefix}stages.json"
)
save_views ''
```

Run `save_views restart-` after restart. Keep two screenshots, one showing the source-labelled
views and one showing the offline decision and simulated receipt. After
stopping the capture and panel, verify the worker is still inactive. Hash
all finalized outputs from inside the run directory, without overwriting an
existing manifest.

```bash
cd "$S9_RUN"
set -o pipefail
( set -C; find . -maxdepth 1 -type f ! -name SHA256SUMS -print0 |
  sort -z | xargs -0 sha256sum > SHA256SUMS )
sha256sum -c --strict SHA256SUMS
```

## Verify S9 on this laptop

| Measurement | Method and evidence |
| --- | --- |
| Environment | Commit, OS/kernel/architecture, Python and package versions, CPU model, logical CPUs and RAM. Record with the run ID and UTC window. |
| Startup and recovery | Measure launch-to-first healthy `/health` and UI load, graceful shutdown exit, then restart-to-first healthy `/health`. Record monotonic durations and correlate the persisted event ID. |
| CPU and RAM | Sample console and collector process PIDs separately at 1 Hz across 30 s idle and during the bounded probe. Record the method, sample count, median and peak RSS and CPU usage. A suitable sampler is `pidstat -u -r -p <pid> 1 <samples>`. |
| Capture delivery | Record transmitted/received counts, wall-clock probe window, B5 count, parse errors and queue drops. With separately approved same-scope independent PCAP, compare counts and record tcpdump kernel drops. Without it, mark kernel capture loss unmeasured. |
| API and UI latency | Record one cold and ten warm offline governed-fixture requests with `persist:false` and curl `%{time_total}`. Report median and p95 with sample count. Keep B5 first-observed UI delay and the three-second polling cadence separate from ping RTT. B5 records processing timestamps. |
| Journal and evidence | Save screenshots, API responses, command/exit logs, worker status, source and artifact hashes, and SQLite files after shutdown. Verify manifest. Keep evidence outside Git. |

These are environment-specific demo measurements. Final S9 acceptance
requires an independently reviewed fresh run with the expected source
labels, statuses, latency/resource evidence and traceable restart. The
disposable qualification does not authorize a production worker or lab
containment during the presentation.

## Engineering verification

From the worktree, the targeted rootless regression suite passed all 147
tests with the trusted external resource root. It covers separate source
states, unsafe and corrupt inputs, existing offline scoring and receipt
semantics, failure recovery, and durable restart.

```bash
PYTHONPATH=src HOMENET_AISS_RESOURCE_ROOT=/home/mishaz/Documents/homenet-aiss \
  /home/mishaz/Documents/homenet-aiss/.venv/bin/python -m pytest -q --disable-warnings \
  tests/test_web_console.py tests/test_live_observer_api.py tests/test_lab_live_shadow.py \
  tests/test_lab_v2.py tests/test_service_and_api.py tests/test_capstone_running_service.py \
  tests/test_live_ingestion.py tests/test_pcap_replay.py tests/test_panel_cli.py \
  tests/test_nft_lab.py tests/test_network_actions.py
```

A separate rootless Chromium rehearsal on the laptop used SHA-256 verified
copies of the two archives. It showed 12 B5 observations, a disabled
production gate, archived V2 provenance, and an offline fixture decision
with six stages and a simulated `MONITOR` receipt. The browser recovered
from a scoped shadow endpoint error and reloaded the same decision after
shutdown and restart. Evidence, including the 1440×900 console
views, is in `~/HN-AISS-P3-S9-ROOTLESS-xj_y75u0`. No fresh lab traffic was
observed during the rehearsal.
