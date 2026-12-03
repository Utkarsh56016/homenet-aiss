"""Single safe operator entrypoint for the HomeNet-AiSS runtime.

Commands that could create namespaces, capture live traffic, or apply network
actions intentionally stop at a read-only/preflight boundary.  The actual
Stage-A/Stage-B procedures remain separately authorized runbooks.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="homenet-aiss")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="check local, rootless runtime prerequisites")
    start = commands.add_parser("start", help="start an explicitly selected non-enforcing mode")
    start.add_argument("--mode", choices=("offline", "operational-replay", "passive-live"), required=True)
    start.add_argument("--db", type=Path, default=Path("runtime_data/operational_events.sqlite3"))
    lab = commands.add_parser("lab", help="read-only lab preflight/status controls")
    lab.add_argument("lab_command", choices=("preflight", "up", "verify", "scenario", "action", "status", "down"))
    lab.add_argument("scenario_name", nargs="?")
    actions = commands.add_parser("actions", help="list persisted action lifecycle events")
    actions.add_argument("--db", type=Path, default=Path("runtime_data/operational_events.sqlite3"))
    logs = commands.add_parser("logs", help="show local evidence/log locations")
    logs.add_argument("--db", type=Path, default=Path("runtime_data/operational_events.sqlite3"))
    commands.add_parser("stop", help="stop only a process explicitly owned by this runtime")
    commands.add_parser("emergency-recover", help="show the separately authorized emergency procedure")
    return parser


def _doctor() -> int:
    checks = {
        "python": sys.executable,
        "nft": shutil.which("nft"),
        "ip": shutil.which("ip"),
        "mode_default": "SIMULATED_OFFLINE",
        "production_worker": "INACTIVE_BY_DEFAULT",
        "enforcement": "NOT_AUTHORIZED",
    }
    print(json.dumps(checks, sort_keys=True))
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "doctor":
        return _doctor()
    if args.command == "start":
        if args.mode == "offline":
            from homenet_aiss.service.cli import main as offline_main
            return offline_main([])
        if args.mode == "operational-replay":
            from homenet_aiss.operational_v1.cli import main as operational_main
            return operational_main(["replay", "--db", str(args.db)])
        print("passive-live requires the reviewed R3 authorization and capture procedure; no capture started", file=sys.stderr)
        return 2
    if args.command == "lab":
        if args.lab_command == "status":
            print(json.dumps({"mode": "DISPOSABLE_LAB", "status": "OPERATOR_AUTHORIZATION_REQUIRED",
                              "enforcement": "NOT_AUTHORIZED"}, sort_keys=True))
            return 0
        print("lab resource mutation is unavailable from the safe entrypoint; use the separately approved R3/S8 runbook", file=sys.stderr)
        return 2
    if args.command == "actions":
        from homenet_aiss.operational_v1.store import OperationalEventStore
        items, total = OperationalEventStore(args.db).list_action_events()
        print(json.dumps({"items": items, "total_count": total,
                          "execution_mode": "SIMULATED_OFFLINE",
                          "enforcement_status": "NOT_AUTHORIZED"}, sort_keys=True))
        return 0
    if args.command == "logs":
        print(json.dumps({"db": str(args.db), "evidence": "operator-owned runtime directory",
                          "raw_capture": "not opened by this command"}, sort_keys=True))
        return 0
    if args.command == "stop":
        print("no background process is owned by the safe entrypoint")
        return 0
    if args.command == "emergency-recover":
        print("emergency recovery requires the exact approved namespace/action identity and the supervised S8 worker")
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

