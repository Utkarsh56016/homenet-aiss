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
