# S3-B — B5 session finalization missing despite 12 observed ICMP frames

**Recorded:** 2026-12-02
**Engineering status:** `S3_B_CAPTURE_PARTIAL_SESSION_FINALIZATION_FAILED`
**Primary evidence source:** Operator-pasted terminal transcript of the one-shot S3-B owned-namespace capture run.
**Run directory (operator-local; do not add files to Git):** `$HOME/homenet-aiss-evidence/S3B-20261201T185856Z-dAOXonwF`
**Local source commit:** `c1b7e7946edbace20c99705935edbeec8de37486`; 16 existing manuscript modifications must remain untouched.
**Laboratory namespace inodes:** Sender `4026532844`; receiver `4026533149`; observer `4026533202`.

## Facts observed

- Existing B5 capture CLI and Scapy imported successfully in the local project environment.
- The exact S3-A lab identity, routing/addresses and no host-facing lab-interface prechecks passed.
- A unique local evidence directory was created.
- B5 Scapy sniffer and raw `tcpdump -c 12` ran on observer `ha-o0`; readiness checks passed before traffic.
- Operator issued exactly **three** benign ICMP echo requests from `10.250.42.10` to `10.250.42.20` and **three** in reverse. Both commands reported **3 transmitted, 3 received, 0% loss**. Mean RTT `0.072 ms` forward and `0.055 ms` reverse; these are *ping* measurements, not IDS latency.
- `PCAP_PROCESS: EXIT_0` and `B5_PROCESS: EXIT_0` printed.
- B5 JSONL parsed and contained exactly `SESSION_START:1`, `DEVICE_OBSERVED:2`, `PACKET_OBSERVED:12`, `DEVICE_UPDATED:10`. Flow directions were `10.250.42.10→10.250.42.20 ICMP:6`, and reverse ICMP:6.
- Python audit found **no unique `SESSION_STOP`** and stopped with `STOP: Missing or duplicate B5 session stop`, triggering `RESULT: S3-B STOP/FAIL (exit 1 at line 199)`.
- Therefore, the script **never executed its later independent raw PCAP packet counting or SHA-256 manifest step**. Do not infer PCAP length/hash merely from `tcpdump` exit code; inspect existing files read-only. No automatic traffic rerun.

## Strong code-supported hypothesis (not yet proven by saved logs)

In `src/homenet_aiss/ingestion/sniffer.py`, the B5 `LiveSniffer.start()` creates a daemon duration `threading.Timer(self.duration_seconds, self.stop)`. `stop()` sets `self._running=False` early, before draining queue, writing `SESSION_STOP` and closing the logger; a concurrent invocation sees `if not self._running: return self.session_record`, which does **not** wait for finalization. In `src/homenet_aiss/ingestion/cli.py`, the main loop terminates when `sniffer.is_running` becomes False, then its `finally` invokes `sniffer.stop()` and the process may exit while the daemon stop-timer thread is still running. This plausibly produces an incomplete JSONL footer even with process exit code 0.

Evidence needed to discriminate: inspect existing `b5-console.txt` for `Stop UTC: None` or other shutdown summary, `tcpdump-console.txt` for capture count, JSONL last event and PCAP packet count/hash. Do **not** retroactively fabricate `SESSION_STOP`.

Tests in `tests/test_live_ingestion.py` exercise direct `stop()` but do not currently demonstrate timer-initiated and main-thread-concurrent `stop()` finalization. The missing event must be treated as a real lifecycle contract failure, not ignored just because packet parsing succeeded.

## Next — read-only forensic inspection of *existing* evidence

```bash
bash <<'BASH'
set -Eeuo pipefail
run_dir="$HOME/homenet-aiss-evidence/S3B-20261201T185856Z-dAOXonwF"
[ -d "$run_dir" ] || { echo "STOP: evidence directory absent"; exit 1; }
echo "========== EXISTING B5 CONSOLE LOG =========="
sudo sed -n '1,160p' "$run_dir/b5-console.txt"
echo "========== EXISTING TCPDUMP CONSOLE LOG =========="
sudo sed -n '1,100p' "$run_dir/tcpdump-console.txt"
echo "========== READ-ONLY JSONL EVENT AUDIT =========="
sudo "$PWD/.venv/bin/python" - "$run_dir/b5-capture.jsonl" <<'PY'
import json, sys
from collections import Counter
from pathlib import Path
path=Path(sys.argv[1])
events=[json.loads(line) for line in path.read_text().splitlines() if line.strip()]
counts=Counter(row["event_type"] for row in events)
observed=[row["data"] for row in events if row["event_type"]=="PACKET_OBSERVED"]
flows=Counter((row.get("src_ip"),row.get("dst_ip"),row.get("protocol")) for row in observed)
print("EVENT_COUNTS:",dict(counts))
print("FLOW_COUNTS:",dict(flows))
print("FIRST_EVENT:",events[0]["event_type"] if events else None)
print("LAST_EVENT:",events[-1]["event_type"] if events else None)
for row in events:
    if row["event_type"]=="SESSION_STOP":
        data=row["data"]
        print("SESSION_STOP:",{k:data.get(k) for k in ("stop_timestamp_utc","observed_packet_count","parse_error_count","ingestion_queue_drop_count")})
PY
echo "========== READ-ONLY PCAP INSPECTION =========="
sudo tcpdump -nn -r "$run_dir/ha-o0-icmp.pcap" 'icmp and src net 10.250.42.0/24 and dst net 10.250.42.0/24' 2>/dev/null | awk 'END {print "PCAP_MATCHING_ICMP_FRAMES:", NR}'
echo "========== EXISTING EVIDENCE HASHES =========="
sudo sha256sum "$run_dir/b5-capture.jsonl" "$run_dir/ha-o0-icmp.pcap" "$run_dir/b5-console.txt" "$run_dir/tcpdump-console.txt"
echo "RESULT: S3-B READ-ONLY FORENSIC INSPECTION COMPLETED"
BASH
```

**No packets, capture sessions, code edits, root network changes, or overwrite.** Root privileges are used only to read files created by the sudo-owned capture processes. Operator pastes output; then update status.

## Bounded Codex / GSD repair scope (after forensic confirmation)

**Objective:** Ensure exactly-once `SESSION_STOP` recording, final timestamp, complete drain/flush and idempotent caller-visible completion when duration timer, capture count, CLI main thread, and signal handler initiate concurrent stop.

**Relevant files:** `src/homenet_aiss/ingestion/sniffer.py`, `src/homenet_aiss/ingestion/cli.py`, `tests/test_live_ingestion.py` and one new narrowly scoped regression test if necessary. Use `docs/LIVE_INGESTION_RUNBOOK.md` for the agreed event contract.

**Constraints:** Inspect existing implementation before changing anything; no changes to research datasets, frozen models/features/thresholds, service/demo or historical research outputs. No privileged networking or traffic in tests. Preserve JSONL event schema and documented CLI flags. Do not make daemon timer / consumer threads exit before completion; concurrent stop calls should serialize or wait for finalized state outside locks. Avoid deadlocks with queue drain; do not silently claim successful shutdown if final record not persisted.

**Acceptance:** Deterministic rootless regression test reproduces concurrent timer/main-thread stop race using synchronization barriers; fails before the fix and passes after. Assert one non-null-stop-timestamp `SESSION_STOP` appears after packet observations, no loss or duplicates across concurrent `stop()`; ensure repeated `stop()` returns finalized record. Existing B5 and replay regression suites pass; evidence includes exact test commands/results and Git SHA. Then a **new unique** bounded S3-B lab capture execution (not overwriting this failed run) must independently verify the behavior before declaring `PASSIVE_CAPTURE_ACCEPTED`.

**Research limitations:** B5 metadata may be timestamped at processing time while PCAP replay is from packet capture time; S4 must not require equality of these timestamps. S3-B alone does not establish full 115-feature live model inference, production IDS latency, or measured physical NIC zero leakage.

---

## S3-B forensic audit of preserved files: RESULTS (2026-12-02)

**Source:** Operator-pasted output of the read-only `S3-B READ-ONLY FORENSIC INSPECTION COMPLETED` block; original failed capture and JSONL were not altered or rerun.

| Forensic item | Verified observed value |
|---|---|
| B5 CLI capture session | `HN-AISS-CAPTURE-S3B-001`, observer `ha-o0`, bounded to 14.0s, queue capacity 10000 |
| B5 console `Stop UTC` | **`None`** despite process returning exit code 0 |
| B5 console observed packets | **12**; parse errors **0**; ingestion drops **0**; observed devices **2** |
| JSONL `SESSION_START` | 1, first event |
| JSONL `PACKET_OBSERVED` | 12, 6 each direction, `ICMP` |
| JSONL device events | 2 `DEVICE_OBSERVED`, 10 `DEVICE_UPDATED` |
| JSONL `SESSION_STOP` | **0**, final event was `PACKET_OBSERVED` |
| tcpdump console | `12 packets captured`, `12 packets received by filter`, `0 packets dropped by kernel` |
| PCAP read-only count | Exactly **12** matching ICMP frames from owned lab subnet |
| B5 JSONL SHA-256 | `fe9e1dc463dc2c7179162e4a17f3eb2d08c0c224f50ec545729536c6f94a7ae3` |
| Raw PCAP SHA-256 | `4a2950a769192c7d78826da709f080cf31dca26665645ccc08db730def0a2131` |
| B5 console SHA-256 | `4dc68e8258008f542507aa23df989134b2fd439ba72d03f546f749ed7ad26d3e` |
| tcpdump console SHA-256 | `5df7a71807e1aac7c15615df4e362be6d5f689613d55f9fbae43a95b81e4d801` |

**Gate subdivision:**

- `S3_B_BOUNDED_PACKET_OBSERVATION_VERIFIED` for the **one** bounded run: 12 packet records with directional agreement and no reported B5 parsing/queue errors, plus independently confirmed 12-frame PCAP and tcpdump-reported zero kernel drops. This does not generalize to a lossless-capable sniffer under load.
- `S3_B_SESSION_FINALIZATION_FAILED`: no final timestamp and no JSONL `SESSION_STOP` despite process exit 0. **Full `PASSIVE_CAPTURE_ACCEPTED` remains blocked.**
- `PCAP_REPLAY_VERIFIED` remains **pending**. The existing 12-frame raw PCAP is a valid candidate for a separate S4 replay verification without producing any more packets.

**Refined root-cause hypothesis, still to be reproduced in a deterministic test:** `sniffer.stop()` sets `_running=False` before the timer thread completes finalization. A concurrent CLI `stop()` call returns its still-unfinalized session record, exits the process and terminates the daemon timer thread before `logger.log_session_stop()`. The observed console's `Stop UTC: None` directly supports incomplete finalization; it does not by itself establish the precise thread interleaving. No exception trace was present in the provided B5 console.

### GSD / Codex scoped repair now warranted

**Discuss:** B5 packet metadata and tcpdump capture agree; fix only the B5 lifecycle finalization contract. No new lab traffic needed to reproduce the race in tests.

**Plan:** Inspect the existing `LiveSniffer` state/locks/timer/queue drain, CLI signal handler and previous mocked lifecycle tests. Write a deterministic regression that blocks the first `stop()` after publishing `is_running=False` and asserts the second concurrent caller does not return early, the timestamp becomes non-null and exactly one final `SESSION_STOP` appears **after** packet events. Include duration-triggered stop and repeated idempotent stop. Reproduce failure before change.

**Execute:** Implement minimum thread-safe finalization state/event. A caller encountering stop-in-progress waits **outside** `_lock` until the winner finalizes, rather than immediately returning. Publish completion only after log flush/closure and queue drain (or propagate a clear error). Ensure timer/CLI/signal/count-limit stop paths cannot deadlock and failure is not silently reported as success. Preserve CLI flags and JSONL event schema.

**Verify:** Run deterministic targeted B5 tests and relevant PCAP replay regression tests using local `.venv/bin/python`, capturing command, test output, Git SHA and diff. Do not run privileged network tests, regenerate any governed synthetic vector, or change research fixtures, model artifacts, thresholds or manuscripts.

**Ship:** Report test evidence and only scoped source changes. Local checkout is `c1b7e794...` with 16 preexisting uncommitted manuscript modifications; **do not perform `git pull`, `git reset`, `git clean` or stage unrelated files**. If branching/commit is needed, use a separate local fix branch and explicitly stage only scoped B5 files. A successful code test is engineering acceptance of the patch, not acceptance of the original incomplete S3-B run. Reverify in a **new** unique lab capture run before full capture acceptance.

**Independent workstream:** S4 replay of the already hashed immutable PCAP can proceed even while this B5 lifecycle patch is being prepared, provided S4 outputs go into a new directory, no original files are modified, original PCAP hash is checked, and the comparison treats processing timestamps and packet timestamps separately.

---

## B5 concurrency fix and S3-B2 verification contract (2026-12-02)

Operator reported Codex fix commit cdbb1d4a6c33d9fac6519f20bd3377c5f4b1f0a8 pushed on fix/b5-capture-lifecycle.
Independent GitHub review confirmed branch tip and exactly three modified files: src/homenet_aiss/ingestion/sniffer.py, cli.py and tests/test_live_ingestion.py.
The modified stop() serializes concurrent callers with a completion event, drains the consumer before logging the final session event, preserves finalization errors, and routes SIGINT/SIGTERM to CLI foreground shutdown.

Operator/Codex test report: deterministic overlapping-stop regression failed before repair (second stop returned before finalization) and passed after repair (1.09s).
Fifty-two tests in 6.13s reportedly passed in live ingestion, PCAP replay, B6A feature contract and stream stats reference parity. These were not independently rerun here.
Draft PR #1 opened: https://github.com/Utkarsh56016/homenet-aiss/pull/1 . GitHub reported it mergeable; fix branch is one commit ahead, 38 behind main due to separate main-line work. Do not merge until S3-B2 passes and reviewed; no blind local pull/reset/clean because 16 manuscript changes exist.

### S3-B2 test authorization / acceptance contract

- Use only local fix branch at exact cdbb1d4 SHA, with original S3-A namespace inodes sender=4026532844, receiver=4026533149, observer=4026533202.
- Verify no lab default/external routes, expected endpoint IPv4 and veth peer routes, exactly two bridge ports, no host-facing lab link, no processes in namespaces before capture.
- Start the patched B5 CLI on observer interface ha-o0 with BPF restricted to IPv4 ICMP between 10.250.42.10 and 10.250.42.20; unbuffered stdout, 18s duration and a 35s outer watchdog.
- Once CLI readiness confirmed, send exactly three benign ICMP echo requests in each direction. Save each ping transcript, B5 JSONL and CLI console in a fresh unique S3B2 evidence directory outside the repo.
- Accept only if JSONL has exactly one SESSION_START and one SESSION_STOP, stop timestamp populated, footer last, observed_packet_count=12, six ICMP packets in each direction, 0 reported parse/queue errors, and CLI reports a completed session.
- Record run directory, exact Git SHA, namespace inodes, BPF, timestamp and SHA-256 hashes; never overwrite the original failed S3-B artifacts.
- No new PCAP necessary for B5 lifecycle revalidation: original 12-frame PCAP is retained and hashed for independent S4 replay. Never claim simultaneous fresh B5/PCAP parity from two separate sessions.
- Any failed watchdog or finalization must STOP; no blind rerun. No live 115-feature inference or network enforcement authorized by this B5 test.

Gate B5_LIFECYCLE_PATCH_CODE_REVIEW_PASSED; PASSIVE_CAPTURE_ACCEPTED pending S3-B2 live runtime evidence.