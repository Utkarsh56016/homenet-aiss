"""Rootless tests for the safe local demonstration launcher."""
from __future__ import annotations

import json
import os
import socket
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "homenet-aiss.sh"
PYTHON = Path(os.environ.get("HOMENET_AISS_PYTHON", "/home/mishaz/Documents/homenet-aiss/.venv/bin/python"))


def _port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _env(tmp_path: Path, port: int) -> dict[str, str]:
    env = os.environ.copy()
    env.update({
        "HOMENET_AISS_PYTHON": str(PYTHON),
        "HOMENET_AISS_DEMO_DIR": str(tmp_path / "runtime"),
        "HOMENET_AISS_SERVER_PORT": str(port),
        "HOMENET_AISS_RESOURCE_ROOT": str(ROOT),
    })
    return env


def _run(args: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(SCRIPT), *args], cwd=ROOT, env=env, text=True,
                          capture_output=True, timeout=90)


def test_verify_is_loopback_offline_and_rejects_other_modes(tmp_path):
    env = _env(tmp_path, _port())
    verified = _run(["verify", "--mode", "demo"], env)
    assert verified.returncode == 0, verified.stderr
    assert "OFFLINE_DEMO" in verified.stdout
    blocked = _run(["verify", "--mode", "live"], env)
    assert blocked.returncode != 0
    assert "only offline demo is enabled" in blocked.stderr


def test_up_status_demo_and_down_use_actual_pipeline(tmp_path):
    env = _env(tmp_path, _port())
    started = _run(["up", "--mode", "demo"], env)
    assert started.returncode == 0, started.stderr
    assert "Started offline demo" in started.stdout
    runtime = tmp_path / "runtime"
    try:
        status = _run(["status"], env)
        assert status.returncode == 0, status.stderr
        assert "RUNNING" in status.stdout and "SIMULATED_OFFLINE" in status.stdout
        payload = json.loads((runtime / "last-demo.json").read_text())
        assert payload["persisted"] is True
        assert payload["decision_record"]["record_role"] == "APPLICATION_DEMO_EVENT"
        assert payload["decision_record"]["action_receipt"]["status"] == "SIMULATED"
        health = _run(["health"], env)
        assert health.returncode == 0
        health_payload = json.loads(health.stdout)
        assert health_payload["mode"] == "OFFLINE_DEMO"
        assert health_payload["action_mode"] == "SIMULATED_OFFLINE"
    finally:
        stopped = _run(["down"], env)
        assert stopped.returncode == 0, stopped.stderr
    assert _run(["status"], env).returncode != 0
