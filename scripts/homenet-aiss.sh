#!/usr/bin/env bash
# Safe, loopback-only HomeNet-AiSS demonstration launcher.
# This script deliberately supports only the offline demo mode.  It never
# invokes sudo, packet capture, namespace operations, firewall tools, or S8.
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
PYTHON_BIN="${HOMENET_AISS_PYTHON:-$ROOT_DIR/.venv/bin/python}"
if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="${PYTHON:-python3}"
fi

MODE="${HOMENET_AISS_MODE:-demo}"
PORT="${HOMENET_AISS_SERVER_PORT:-8000}"
RUNTIME_DIR="${HOMENET_AISS_DEMO_DIR:-$ROOT_DIR/.homenet-aiss-runtime}"
DB_PATH="${HOMENET_AISS_DB_PATH:-$RUNTIME_DIR/demo_events.sqlite3}"
PID_FILE="$RUNTIME_DIR/server.pid"
LOG_FILE="$RUNTIME_DIR/server.log"
LAST_DEMO="$RUNTIME_DIR/last-demo.json"

export HOMENET_AISS_RESOURCE_ROOT="${HOMENET_AISS_RESOURCE_ROOT:-$ROOT_DIR}"
export PYTHONPATH="$ROOT_DIR/src${PYTHONPATH:+:$PYTHONPATH}"

die() { echo "homenet-aiss: $*" >&2; exit 1; }
require_demo_mode() {
  [[ "$MODE" == "demo" ]] || die "mode '$MODE' is not supported; only offline demo is enabled"
}
ensure_dirs() { mkdir -p "$RUNTIME_DIR"; }

run_preflight() {
  require_demo_mode
  ensure_dirs
  "$PYTHON_BIN" -m homenet_aiss.service.panel_cli --check-only --port "$PORT" --db-path "$DB_PATH"
}

pid_is_ours() {
  local pid="${1:-}"
  [[ "$pid" =~ ^[0-9]+$ ]] || return 1
  kill -0 "$pid" 2>/dev/null || return 1
  [[ -r "/proc/$pid/cmdline" ]] || return 1
  tr '\0' ' ' <"/proc/$pid/cmdline" | grep -Fq 'homenet_aiss.service.panel_cli'
}

read_pid() { [[ -s "$PID_FILE" ]] && tr -d '[:space:]' <"$PID_FILE" || true; }

health_json() {
  "$PYTHON_BIN" - "$PORT" <<'PY'
import json, sys, urllib.request
port = int(sys.argv[1])
with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as response:
    print(json.dumps(json.load(response), sort_keys=True))
PY
}

wait_health() {
  local i
  for i in $(seq 1 80); do
    if health_json >/dev/null 2>&1; then return 0; fi
    sleep 0.1
  done
  return 1
}

run_demo_request() {
  "$PYTHON_BIN" - "$PORT" "$LAST_DEMO" <<'PY'
import json, sys, urllib.request
port, output = int(sys.argv[1]), sys.argv[2]
request = urllib.request.Request(
    f"http://127.0.0.1:{port}/v1/demo/run",
    data=json.dumps({"row_index": 0, "persist": True}).encode(),
    headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(request, timeout=60) as response:
    payload = json.load(response)
import os, tempfile
parent = os.path.dirname(os.path.abspath(output)) or "."
fd, temporary = tempfile.mkstemp(prefix=".last-demo-", dir=parent, text=True)
try:
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, output)
finally:
    try:
        os.unlink(temporary)
    except FileNotFoundError:
        pass
print(json.dumps({
    "event_id": payload.get("event_id"),
    "mode": payload.get("service_metadata", {}).get("mode"),
    "action_mode": payload.get("service_metadata", {}).get("action_mode"),
    "final_action": payload.get("decision_record", {}).get("final_action"),
}, sort_keys=True))
PY
}

start() {
  require_demo_mode
  ensure_dirs
  if [[ -s "$PID_FILE" ]]; then
    local existing; existing="$(read_pid)"
    if pid_is_ours "$existing"; then
      wait_health || die "existing server PID $existing is not healthy"
      echo "Already running: http://127.0.0.1:$PORT/ (PID $existing)"
      return 0
    fi
    rm -f "$PID_FILE"
  fi
  run_preflight >/dev/null
  : >"$LOG_FILE"
  (exec "$PYTHON_BIN" -m homenet_aiss.service.panel_cli --port "$PORT" --db-path "$DB_PATH") \
    >>"$LOG_FILE" 2>&1 &
  local pid=$!
  printf '%s\n' "$pid" >"$PID_FILE"
  if ! wait_health; then
    echo "Server failed readiness; see $LOG_FILE" >&2
    kill "$pid" 2>/dev/null || true
    rm -f "$PID_FILE"
    return 1
  fi
  echo "Started offline demo: http://127.0.0.1:$PORT/ (PID $pid)"
  echo "Database: $DB_PATH"
  run_demo_request
}

stop() {
  local pid; pid="$(read_pid)"
  if [[ -z "$pid" ]] || ! pid_is_ours "$pid"; then
    rm -f "$PID_FILE"
    echo "Stopped (no owned demo server found)."
    return 0
  fi
  kill -TERM "$pid"
  local i
  for i in $(seq 1 50); do
    if ! kill -0 "$pid" 2>/dev/null; then rm -f "$PID_FILE"; echo "Stopped PID $pid."; return 0; fi
    sleep 0.1
  done
  die "owned demo server PID $pid did not stop within 5 seconds; inspect $LOG_FILE"
}

status() {
  local pid; pid="$(read_pid)"
  if [[ -n "$pid" ]] && pid_is_ours "$pid"; then
    echo "RUNNING pid=$pid mode=OFFLINE_DEMO action=SIMULATED_OFFLINE url=http://127.0.0.1:$PORT/"
    health_json
  else
    echo "STOPPED mode=OFFLINE_DEMO action=SIMULATED_OFFLINE"
    return 1
  fi
}

usage() {
  cat <<'EOF'
Usage: scripts/homenet-aiss.sh <verify|up|status|health|logs|demo|down> [--mode demo]

Only the loopback OFFLINE_DEMO / SIMULATED_OFFLINE path is supported.
EOF
}

command_name="${1:-}"
shift || true
while (($#)); do
  case "$1" in
    --mode) (($# >= 2)) || die "--mode requires a value"; MODE="$2"; shift 2 ;;
    --mode=*) MODE="${1#*=}"; shift ;;
    *) die "unknown argument: $1" ;;
  esac
done

case "$command_name" in
  verify) run_preflight ;;
  up) start ;;
  status) status ;;
  health) require_demo_mode; health_json ;;
  logs) [[ -f "$LOG_FILE" ]] && tail -n 80 "$LOG_FILE" || echo "No log yet: $LOG_FILE" ;;
  demo) require_demo_mode; pid="$(read_pid)"; pid_is_ours "$pid" || die "server is not running; run up --mode demo first"; wait_health; run_demo_request ;;
  down) stop ;;
  *) usage; exit 2 ;;
esac
