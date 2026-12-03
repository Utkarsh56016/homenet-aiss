"""API/dashboard seam tests; skipped only when the existing offline runtime deps are absent."""

from __future__ import annotations

import pytest

pytest.importorskip("torch")
from fastapi.testclient import TestClient

from homenet_aiss.service.api import create_app
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService
from homenet_aiss.service.event_store import SQLiteEventStore


def test_operational_api_feed_is_separate_from_offline_events(tmp_path):
    config = ApplicationConfig(runtime_dir=tmp_path, db_path=tmp_path / "offline.sqlite3")
    service = DecisionService(config=config, event_store=SQLiteEventStore(config.db_path))
    client = TestClient(create_app(service=service))
    response = client.get("/v1/operational/events")
    assert response.status_code == 200
    payload = response.json()
    assert payload["items"] == []
    assert payload["source_label"] == "LIVE_PACKET_OBSERVATION"
    health = client.get("/v1/operational/health").json()
    assert health["enforcement_status"] == "NOT_AUTHORIZED"
