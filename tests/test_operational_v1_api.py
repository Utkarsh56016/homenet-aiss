"""API/dashboard seam tests; skipped only when the existing offline runtime deps are absent."""

from __future__ import annotations

from fastapi.testclient import TestClient

from homenet_aiss.service.operational_api import create_operational_app
from homenet_aiss.operational_v1.store import OperationalEventStore


def test_operational_api_feed_is_separate_from_offline_events(tmp_path):
    store = OperationalEventStore(tmp_path / "operational_events.sqlite3")
    store.append({
        "event_id": "HN-AISS-OPS-API-001",
        "created_at_utc": "2026-12-04T00:00:00+00:00",
        "source_label": "LIVE_PACKET_OBSERVATION",
        "action_mode": "SIMULATED_OFFLINE",
        "enforcement_status": "NOT_AUTHORIZED",
    })
    client = TestClient(create_operational_app(tmp_path))
    response = client.get("/v1/operational/events")
    assert response.status_code == 200
    payload = response.json()
    assert payload["items"][0]["event_id"] == "HN-AISS-OPS-API-001"
    assert payload["source_label"] == "LIVE_PACKET_OBSERVATION"
    assert payload["source_provenance"] == "ACTUAL_LIVE"
    assert payload["items"][0]["source_provenance"] == "ACTUAL_LIVE"
    health = client.get("/v1/operational/health").json()
    assert health["enforcement_status"] == "NOT_AUTHORIZED"
    assert health["collector_state"] == "NOT_RUNNING"
    assert client.get("/v1/events").json()["items"] == []


def test_operational_api_reports_replay_provenance_without_live_label(tmp_path):
    store = OperationalEventStore(tmp_path / "operational_events.sqlite3")
    store.append({
        "event_id": "HN-AISS-OPS-API-REPLAY-001",
        "created_at_utc": "2026-12-04T00:00:00+00:00",
        "source_label": "OFFLINE_REPLAY",
        "source_provenance": "OFFLINE_REPLAY",
        "action_mode": "SIMULATED_OFFLINE",
        "enforcement_status": "NOT_AUTHORIZED",
    })
    payload = TestClient(create_operational_app(tmp_path)).get("/v1/operational/events").json()
    assert payload["source_label"] == "OFFLINE_REPLAY"
    assert payload["source_provenance"] == "OFFLINE_REPLAY"
    assert payload["items"][0]["source_label"] == "OFFLINE_REPLAY"


def test_operational_api_exposes_stopped_deception_boundary(tmp_path):
    client = TestClient(create_operational_app(tmp_path))
    health = client.get("/v1/deception/health").json()
    assert health["state"] == "STOPPED"
    assert health["execution_status"] == "NOT_AUTHORIZED"
    assert health["network_effect"] == "NONE"
    assert client.get("/v1/deception/sessions").json()["total_count"] == 0
    evidence = client.get("/v1/deception/evidence").json()
    assert evidence["integrity"] == "VERIFIED"
    assert evidence["total_count"] == 0


def test_operational_app_uses_env_runtime_and_db_paths(tmp_path, monkeypatch):
    runtime = tmp_path / "ops-runtime"
    db_path = tmp_path / "custom" / "events.sqlite3"
    store = OperationalEventStore(db_path)
    store.append({
        "event_id": "HN-AISS-OPS-ENV-001",
        "created_at_utc": "2026-12-05T00:00:00+00:00",
        "source_label": "OFFLINE_REPLAY",
        "action_mode": "SIMULATED_OFFLINE",
        "enforcement_status": "NOT_AUTHORIZED",
    })
    monkeypatch.setenv("HOMENET_AISS_RUNTIME_DIR", str(runtime))
    monkeypatch.setenv("HOMENET_AISS_OPERATIONAL_DB", str(db_path))
    client = TestClient(create_operational_app())
    payload = client.get("/v1/operational/events").json()
    assert payload["total_count"] == 1
    assert payload["items"][0]["event_id"] == "HN-AISS-OPS-ENV-001"
    assert payload["source_provenance"] == "OFFLINE_REPLAY"


def test_operational_api_cli_refuses_non_loopback_bind():
    import pytest
    from homenet_aiss.service.operational_api import main as api_main

    with pytest.raises(SystemExit, match="loopback"):
        api_main(["--host", "0.0.0.0", "--port", "8099"])
