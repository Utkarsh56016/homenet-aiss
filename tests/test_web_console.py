"""Unit and integration tests for HomeNet-AiSS Web Operations Console & Demo Run API."""

from __future__ import annotations

from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from homenet_aiss.service.api import create_app
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService
from homenet_aiss.service.event_store import SQLiteEventStore


@pytest.fixture
def api_client(tmp_path) -> TestClient:
    db_p = tmp_path / "console_test_events.sqlite3"
    config = ApplicationConfig(
        runtime_dir=tmp_path,
        db_path=db_p,
        server_host="127.0.0.1",
        server_port=8000,
        log_level="DEBUG",
    )
    store = SQLiteEventStore(db_path=db_p)
    service = DecisionService(config=config, event_store=store)
    app = create_app(service=service)
    return TestClient(app)


def test_get_root_serves_html_console(api_client):
    resp = api_client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
    html = resp.text
    assert "HOMENET<span>AiSS</span>" in html
    assert "IoT SECURITY DECISION CONSOLE" in html
    assert "DEVICE IMPORTANCE D" in html
    assert "SIMULATED_OFFLINE" in html
    assert "Danmini_Doorbell" in html


def test_static_assets_served(api_client):
    css_resp = api_client.get("/static/app.css")
    assert css_resp.status_code == 200
    assert "--bg: #0e0e0f" in css_resp.text
    assert "--accent: #e2e240" in css_resp.text

    js_resp = api_client.get("/static/app.js")
    assert js_resp.status_code == 200
    assert "getHealth" in js_resp.text
    assert "runDemo" in js_resp.text


def test_post_demo_run_valid(api_client):
    payload = {
        "ae_seed": 42,
        "context_preset": "CTX_HIGH",
        "policy": "all",
        "row_index": 0,
        "persist": True,
    }
    resp = api_client.post("/v1/demo/run", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["persisted"] is True
    assert data["event_id"] is not None
    assert data["event_id"].startswith("HN-AISS-DEMO-")
    assert data["decision_record"]["device_name"] == "Danmini_Doorbell"
    assert data["decision_record"]["source_identifier"] == "FIXTURE-DEMO-DANMINI-10-20260818:row:0"
    assert data["decision_record"]["context"]["composite_risk_r"] == 2
    assert data["decision_record"]["final_action"] == "MONITOR"


def test_post_demo_run_out_of_bounds_fails(api_client):
    payload = {
        "row_index": 100,  # Only 10 rows in sample
    }
    resp = api_client.post("/v1/demo/run", json=payload)
    assert resp.status_code == 422


def test_post_demo_run_mismatched_device_fails(api_client):
    payload = {
        "device_name": "Ecobee_Thermostat",
        "row_index": 0,
    }
    resp = api_client.post("/v1/demo/run", json=payload)
    assert resp.status_code == 422


def test_web_console_content_safeguards():
    static_dir = Path("src/homenet_aiss/service/static")
    html_content = (static_dir / "index.html").read_text()
    js_content = (static_dir / "app.js").read_text()
    css_content = (static_dir / "app.css").read_text()
    doc_content = Path("docs/web-console.md").read_text()

    combined = f"{html_content}\n{js_content}\n{css_content}"

    # Verify no SentinelTrack, Supabase, or fake tracking semantics remain
    assert "SentinelTrack" not in combined
    assert "Supabase" not in combined
    assert "fake_gps" not in combined
    assert "battery" not in combined
    assert "coordinates" not in combined
    assert "⚠️" not in combined

    # Verify zero innerHTML in app.js
    assert "innerHTML" not in js_content

    # Verify terminology safeguards
    assert "DEVICE IMPORTANCE D" in html_content
    assert "prevented a false disruption" not in combined
    assert "prevented a false positive" not in combined
    assert "vlan" not in combined.lower()
    assert "quarantine" not in combined.lower()

    # Verify docs polling terminology
    assert "Real-time summary" not in doc_content
    assert "WebSocket" not in doc_content
    assert "SSE" not in doc_content or "not mislabeled as SSE" in doc_content or "not sse" in doc_content.lower() or "not imply sse" in doc_content.lower()
    assert "POLL 3s" in html_content or "POLL 3s" in js_content
