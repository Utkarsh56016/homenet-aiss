# Milestone A passive B5 monitoring

**Gate** — Engineering verification uses a fake Scapy driver with the real
B5 engine and supervisor. A privileged observer rehearsal is a separate
operator decision. S8 production remains unavailable and unauthorized.
Canonical live 115-feature inference remains NO-GO, and V1/V2 remain shadow-only.

## Discuss and plan

The accepted S9 baseline is `44f2f9e18300583e21842d1a762f13c07ede85a8`.
The manifest at `~/HN-AISS-P3-S9-nkqS3GO9` verified read-only. Its terminal
record covers 12 B5 observations, frozen offline scoring and service
restart. It records the uncollected browser screenshots and the lack of
active collector resource and independent kernel-loss measurements.

Run a single B5 supervisor in the existing `hn-aiss-observer` namespace.
The declared topology is `lo`, Ethernet bridge `br-ha0`, and exactly its
two lab veth ports `ha-o0` and `ha-o1`. Capture solely on `ha-o0` using
`ip and icmp and host 10.250.42.10 and host 10.250.42.20`. The accepted
sender and receiver identities and each veth peer still require operator
verification. The mount, boot ID and three interface indices are pinned.
The supervisor and child check topology before capture. The supervisor
also checks identity during capture. The process never enters another
namespace itself. There is no host or physical interface fallback.

The trusted boundary includes the operator account, approved program and
dependencies, supervisor-owned private spool, systemd and the Linux kernel.
FastAPI is an ordinary loopback reader. A local administrator or another
process acting as the same UID can alter files or change topology, so
exclude other writers and do not modify namespace topology during the run.
Privileges in the example are limited to `CAP_NET_RAW` inside the approved
namespace. That capability alone does not prohibit packet transmission.
The reviewed program opens a passive B5 collector and has no transmit path.

| Interface | Contract |
| --- | --- |
| Supervisor | One process lock per dedicated spool, one B5 child, bounded readiness and stop waits. A Linux parent-death signal kills an orphaned collector. |
| Lifecycle | `STARTING → RUNNING → STOPPING → STOPPED` for completed sessions. `FAILED` records an error and `RECOVERING` records interruption or retry backoff. Atomic state and receipts provide timestamps and outcomes. |
| Evidence | Unique session directory and JSONL, exactly one final footer for every completed session, verified provenance, footer count and SHA-256. Incomplete evidence stays byte-preserved and receives a failed receipt, never an invented footer or replay. |
| Capacity | Rotate at 60 seconds by default or approximately 1 MiB. Each child has a hard 2 MiB file limit, a 512-packet B5 queue and a 32 MiB free-space reserve. At the configured retained-session limit the supervisor stops and records `RETENTION_LIMIT`. Failed sessions count toward the limit. |
| Recovery | Child retries back off for 2 or 4 seconds. Three consecutive failed sessions prevent further capture in that spool, including across supervisor restart. Resume the same spool only with identical configuration and existing capacity. Start a new approved spool after archiving or investigating the stopped one. |
| API | `GET /v1/lab/monitoring` reports state, freshness, totals, bounds and last finalized counters. The existing observation endpoint follows the current session when `HOMENET_AISS_MONITOR_ROOT` is set. Quiet traffic can produce a stale packet feed while the supervisor heartbeat remains healthy. |

Default 64-session retention caps capture data at 128 MiB plus bounded
metadata and filesystem overhead. The interface shows failed and stale states
independently of packets. Disk budgeting applies to the dedicated spool.
Use the host journal's own retention for systemd diagnostics.

## Execute after separate R2 authorization

Begin with this read-only inspection as the ordinary operator.

```bash
cd /home/mishaz/Documents/homenet-aiss-monitoring
git rev-parse HEAD
git status --short
uname -srm
systemd --version | head -1
systemctl show --property=ActiveState --value homenet-s8-worker.service
cat /proc/sys/kernel/random/boot_id
/usr/bin/ip netns list
```

Require the reviewed clean commit, x86_64 Linux, systemd support for
`NetworkNamespacePath`, all three owned namespaces and an inactive
production worker. With separate approval for privileged read-only
inspection, verify the following from the intended host console.

```bash
sudo /usr/bin/stat -Lc '%i %n' /proc/1/ns/net /run/netns/hn-aiss-observer
for ns in hn-aiss-observer hn-aiss-sender hn-aiss-receiver; do
  sudo /usr/bin/ip -n "$ns" -j -d link show
  sudo /usr/bin/ip -n "$ns" -j addr show
  sudo /usr/bin/ip -n "$ns" -j -4 route show table all
  sudo /usr/bin/ip -n "$ns" -j -6 route show table all
done
```

Confirm distinct initial-host and observer inodes, the expected
observer bridge and both veth peer paths, the existing endpoint addresses,
and no external routes or physical uplink. Review the same boundaries in
the [S9 runbook](P3_S9_OPERATOR_RUNBOOK.md) and [hands-on protocol](HANDS_ON_VALIDATION_PROTOCOL.md).
Preserve the sanitized inventory. Stop if the review is inconclusive.
The collector does not create, configure or delete any namespace.

After approval, use one fresh directory and the independently reviewed
values. Leave the privileged observer in a named transient service and
run the console as the ordinary user. This rehearsal configures 60-second
sessions, room for 32 sessions and an outer 22-minute runtime bound.

```bash
umask 077
RUN="$(mktemp -d "$HOME/HN-AISS-MILESTONE-A-XXXXXXXX")" || exit 1
mkdir -m 700 "$RUN/spool"
CODE="$(git rev-parse HEAD)"
BOOT_ID="$(cat /proc/sys/kernel/random/boot_id)"
HOST_INODE='<reviewed initial host PID 1 netns inode>'
OBSERVER_INODE='<reviewed observer netns inode>'
CAPTURE_IFINDEX='<reviewed ha-o0 index>'
BRIDGE_IFINDEX='<reviewed br-ha0 index>'
PEER_IFINDEX='<reviewed ha-o1 index>'
UNIT="$(basename "$RUN" | tr A-Z a-z)-observer"
DEMO_PY=/home/mishaz/Documents/homenet-aiss/.venv/bin/python
printf '%s\n' "$CODE" > "$RUN/code-commit.txt"

start_observer() {
  sudo systemd-run --unit="$UNIT" --service-type=exec \
    --uid="$(id -u)" --gid="$(id -g)" --working-directory="$PWD" \
    --setenv="HOME=$HOME" --setenv="PYTHONPATH=$PWD/src" \
    --property=NetworkNamespacePath=/run/netns/hn-aiss-observer \
    --property=CapabilityBoundingSet=CAP_NET_RAW --property=AmbientCapabilities=CAP_NET_RAW \
    --property=NoNewPrivileges=yes --property=KillMode=mixed --property=TimeoutStopSec=12s \
    --property=Restart=no --property=RuntimeMaxSec=22min --property=TasksMax=12 \
    --property=MemoryMax=256M \
    "$DEMO_PY" -m homenet_aiss.ingestion.monitor --spool "$RUN/spool" \
    --git-commit "$CODE" --boot-id "$BOOT_ID" --host-inode "$HOST_INODE" \
    --observer-inode "$OBSERVER_INODE" --capture-ifindex "$CAPTURE_IFINDEX" \
    --bridge-ifindex "$BRIDGE_IFINDEX" --peer-ifindex "$PEER_IFINDEX" \
    --session-seconds 60 --retain-sessions 32
}
start_observer
printf 'Run directory %s\nObserver unit %s.service\n' "$RUN" "$UNIT"
```

The same reviewed command function is used for the one controlled restart
once systemd has released the unit. There is no outer automatic restart
during the bounded operator rehearsal. A future deployed outer service
restart policy must have its own systemd start-rate limit.

In a separate shell, substitute the printed `RUN` and launch the same S9
panel with a fresh SQLite database. The old standalone JSONL input still
works when the monitoring spool variable is unset.

```bash
cd /home/mishaz/Documents/homenet-aiss-monitoring
RUN='<printed run directory>'
export PYTHONPATH="$PWD/src"
export HOMENET_AISS_RESOURCE_ROOT=/home/mishaz/Documents/homenet-aiss
export HOMENET_AISS_MONITOR_ROOT="$RUN/spool"
DEMO_PY=/home/mishaz/Documents/homenet-aiss/.venv/bin/python
"$DEMO_PY" -m homenet_aiss.service.panel_cli --db-path "$RUN/events.sqlite3"
```

## Verify and stop

1. Confirm `RUNNING` at `http://127.0.0.1:8000/v1/lab/monitoring` and
   `SUPERVISED_CAPTURE` at `/v1/lab/observation`. Keep the console and
   observer open for a bounded 20-minute aggregate rehearsal.
2. Include a quiet period to verify stale observations with a fresh
   supervisor heartbeat. Only if separately scoped and authorized, use the
   benign six-request S9 probe during a stable session. Record the probe
   and receipt, with loss relative to the probe distinguished from
   independently measured kernel loss.
3. Collect baseline and post-run worker state, supervisor and child RSS/CPU
   every second, spool bytes periodically, and session receipts. For
   service-level measurements preserve
   `systemctl show "$UNIT" -p MainPID -p MemoryCurrent -p MemoryPeak -p CPUUsageNSec -p TasksCurrent`.
   Keep command times, maxima, medians and sample counts. Expect one child,
   bounded memory without growth across rotations and disk within the
   configured quota. Compare the final count to the evidence artifacts.
4. From the observer launch shell stop with `sudo systemctl stop "$UNIT"`.
   Confirm no collector remains and the last ready session has a verified
   terminal receipt. Restart using `start_observer` in the same approved
   boot/topology, capture a new session, and stop again. Confirm old hashes
   match and no session ID appears twice. Stop the ordinary panel with
   Ctrl+C.
5. Preserve the unit logs with `journalctl -u "$UNIT" --no-pager` and
   export both read-only JSON endpoints, S8 status, topology inventory,
   config, resource samples, B5 receipts and raw logs. Check one footer
   with non-null stop timestamp and a matching parsed count per completed
   session. Use a fresh manifest after all writers exit.

```bash
cd "$RUN"
set -o pipefail
( set -C; find . -type f ! -name SHA256SUMS -print0 |
  sort -z | xargs -0 sha256sum > SHA256SUMS )
sha256sum -c --strict SHA256SUMS
```

If readiness, identity, resources, shutdown or evidence checks fail, retain
the failed attempt, stop the named observer unit, and review before a new
attempt. Leave lab topology, S8 worker, and firewall alone. At capacity,
archive and verify the complete stopped spool before using a new directory.

## Limitations and next gate

A hard crash can leave partial JSONL and an incomplete last session.
A new session has a gap while the old child stops and the new child binds.
Drops during such gaps and kernel loss are outside B5 queue-drop counters.
A hard cap or I/O failure records an unsuccessful session and can leave
metrics stale if the host cannot persist new state. Network ownership checks
are periodic between observations, and a privileged topology writer could
race them. An uninterruptible kernel task can require manual recovery.
The next gate is the separately authorized, bounded operator rehearsal with
real benign capture, verified source and resource receipts, and no production
actuation. Neither research nor actuation gates advance with this milestone.

Platform details are documented in the
[systemd execution manual](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)
and [Linux parent-death signal manual](https://man7.org/linux/man-pages/man2/PR_SET_PDEATHSIG.2const.html).

## Rootless verification

Code under test is `f299dc1dcccb5c068c93dcc61b59cb06e783a8ec`.
The targeted regression run passed 158 tests. It exercised normal and
size rotation, hard supervisor death, interrupted receipt recovery,
restart-budget persistence, competing writers, scope refusal, disk
reserve, footer integrity, stale API state and the existing offline,
shadow, replay and simulated-action paths.

```bash
PYTHONPATH=src HOMENET_AISS_RESOURCE_ROOT=/home/mishaz/Documents/homenet-aiss \
  /home/mishaz/Documents/homenet-aiss/.venv/bin/python -m pytest -q --disable-warnings \
  tests/test_monitoring.py tests/test_live_ingestion.py tests/test_live_observer_api.py \
  tests/test_pcap_replay.py tests/test_web_console.py tests/test_service_and_api.py \
  tests/test_capstone_running_service.py tests/test_lab_live_shadow.py tests/test_lab_v2.py \
  tests/test_network_actions.py tests/test_nft_lab.py tests/test_panel_cli.py
```

A loopback Chromium smoke test rendered supervised B5 provenance and the
monitoring status with the expected 512-packet queue capacity,
`OFFLINE_DEMO` and `NOT_AVAILABLE · NOT_AUTHORIZED`. The production
worker returned `inactive` in a read-only service status query.

The isolated rootless resource rehearsal ran for 57.889 seconds across
one supervisor restart, with two-second sessions and 32 retained slots.
It finalized 25 unique sessions and recorded 1,039 injected observations,
zero parse errors and zero queue drops. Across 117 samples at 0.5-second
intervals the supervisor median and peak RSS were 55,604 and 55,712 KiB.
Child median and peak RSS were 55,164 and 55,460 KiB. Maximum concurrent
collector children was one. Capture JSONL totaled 1,229,164 bytes, with a
maximum of 49,673 bytes in one file. These are process RSS samples, which
can include pages shared between the supervisor and child.

Resource evidence, the exact harness, and the session logs are under
`~/HN-AISS-MILESTONE-A-ROOTLESS-mFp13zBJ`. The separate Chromium smoke
evidence is under `~/HN-AISS-MILESTONE-A-ROOTLESS-STwB2dnE`. That harness
also accidentally preloaded the panel modules before forking, so its
process RSS is not used for the isolated collector measurement.
