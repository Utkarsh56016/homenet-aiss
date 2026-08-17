"""Comprehensive unit, integration, persistence, and REST API tests for HomeNet-AiSS Decision Service."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.demo.artifact_resolver import ArtifactResolver
from homenet_aiss.demo.engine import OfflineDecisionEngine
from homenet_aiss.service.api import create_app
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService
from homenet_aiss.service.event_store import SQLiteEventStore
from homenet_aiss.service.schemas import DecisionRequest


@pytest.fixture
def sample_feature_list() -> list[float]:
    p = Path("fixtures/demo/danmini_validation_sample_10.csv")
    if not p.is_file():
        pytest.skip("Sample CSV fixture not found")
    df = pd.read_csv(p)
    return df.iloc[0].tolist()


@pytest.fixture
def sample_feature_dict(sample_feature_list) -> dict[str, float]:
    names = GovernedContractLoader.FROZEN_115_FEATURE_NAMES
    return dict(zip(names, sample_feature_list))


@pytest.fixture
def isolated_service(tmp_path):
    db_p = tmp_path / "test_events.sqlite3"
    config = ApplicationConfig(
        runtime_dir=tmp_path,
        db_path=db_p,
        server_host="127.0.0.1",
        server_port=8000,
        log_level="DEBUG",
    )
    store = SQLiteEventStore(db_path=db_p)
    return DecisionService(config=config, event_store=store)


@pytest.fixture
def api_client(isolated_service) -> TestClient:
    app = create_app(service=isolated_service)
    return TestClient(app)


# ============================================================================
# 1. SERVICE LAYER TESTS
# ============================================================================


def test_service_computes_known_valid_fixture_result(isolated_service, sample_feature_list):
    req = DecisionRequest(
        device_name="Danmini_Doorbell",
        features=sample_feature_list,
        ae_seed=42,
        context_preset="CTX_LOW",
        policy="all",
        persist=True,
    )
    resp = isolated_service.evaluate_and_record(req)
    assert resp.persisted is True
    assert resp.event_id is not None
    assert resp.event_id.startswith("HN-AISS-DEMO-")

    rec = resp.decision_record
    assert rec["device_name"] == "Danmini_Doorbell"
    assert rec["mode"] == "OFFLINE_DEMO"
    assert rec["action_mode"] == "SIMULATED_OFFLINE"
    assert rec["record_role"] == "APPLICATION_DEMO_EVENT"
    assert rec["scientific_evidence_role"] == "NOT_PUBLICATION_EXPERIMENT_EVIDENCE"
    assert rec["final_action"] == "MONITOR"


def test_service_rejects_unsupported_device(isolated_service, sample_feature_list):
    with pytest.raises(ValueError, match="Unknown device"):
        DecisionRequest(
            device_name="Invalid_Device_Name",
            features=sample_feature_list,
        )


def test_service_rejects_unsupported_seed(isolated_service, sample_feature_list):
    with pytest.raises(ValueError, match="Unsupported AE seed"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=sample_feature_list,
            ae_seed=999,
        )


def test_service_rejects_invalid_policy(isolated_service, sample_feature_list):
    with pytest.raises(ValueError, match="Unsupported policy"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=sample_feature_list,
            policy="INVALID_POLICY",
        )


def test_service_rejects_invalid_v_and_d(isolated_service, sample_feature_list):
    with pytest.raises(ValueError, match="vulnerability_context V must be binary"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=sample_feature_list,
            vulnerability_context=2,
            device_criticality=0,
        )

    with pytest.raises(ValueError, match="device_criticality D must be binary"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=sample_feature_list,
            vulnerability_context=0,
            device_criticality=3,
        )


def test_service_handles_presets_correctly(isolated_service, sample_feature_list):
    req_low = DecisionRequest(
        device_name="Danmini_Doorbell",
        features=sample_feature_list,
        context_preset="CTX_LOW",
    )
    resp_low = isolated_service.evaluate_and_record(req_low)
    assert resp_low.decision_record["context"]["composite_risk_r"] == 0

    req_high = DecisionRequest(
        device_name="Danmini_Doorbell",
        features=sample_feature_list,
        context_preset="CTX_HIGH",
    )
    resp_high = isolated_service.evaluate_and_record(req_high)
    assert resp_high.decision_record["context"]["composite_risk_r"] == 2


def test_service_rejects_context_ambiguity(sample_feature_list):
    # Preset conflicting with explicit
    with pytest.raises(ValueError, match="Conflicting context"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=sample_feature_list,
            context_preset="CTX_LOW",
            vulnerability_context=1,
            device_criticality=1,
        )

    # Incomplete explicit context
    with pytest.raises(ValueError, match="Incomplete explicit context"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=sample_feature_list,
            vulnerability_context=1,
        )


# ============================================================================
# 2. PERSISTENCE & EVENT STORE TESTS
# ============================================================================


def test_event_store_append_and_retrieve(tmp_path):
    store = SQLiteEventStore(tmp_path / "events.sqlite3")
    sample_event = {
        "event_id": "HN-AISS-DEMO-TEST-001",
        "created_at_utc": "2026-08-18T00:00:00Z",
        "device_name": "Danmini_Doorbell",
        "final_action": "MONITOR",
        "schema_version": "1.0.0",
        "detector_results": {"autoencoder": {"seed": 42}},
        "data": "sample_data",
    }
    store.append_event(sample_event)
    retrieved = store.get_event("HN-AISS-DEMO-TEST-001")
    assert retrieved == sample_event


def test_event_store_duplicate_id_fails(tmp_path):
    store = SQLiteEventStore(tmp_path / "events.sqlite3")
    sample_event = {
        "event_id": "HN-AISS-DEMO-DUP-001",
        "created_at_utc": "2026-08-18T00:00:00Z",
        "device_name": "Danmini_Doorbell",
        "final_action": "MONITOR",
    }
    store.append_event(sample_event)
    with pytest.raises(ValueError, match="already exists"):
        store.append_event(sample_event)


def test_event_store_persistence_survives_reinstantiation(tmp_path):
    db_p = tmp_path / "persistent.sqlite3"
    store_1 = SQLiteEventStore(db_p)
    store_1.append_event({
        "event_id": "HN-AISS-DEMO-P1",
        "created_at_utc": "2026-08-18T01:00:00Z",
        "device_name": "Danmini_Doorbell",
        "final_action": "RATE_LIMIT",
    })

    store_2 = SQLiteEventStore(db_p)
    retrieved = store_2.get_event("HN-AISS-DEMO-P1")
    assert retrieved is not None
    assert retrieved["final_action"] == "RATE_LIMIT"


def test_event_store_pagination_and_filtering(tmp_path):
    store = SQLiteEventStore(tmp_path / "events.sqlite3")
    for i in range(15):
        store.append_event({
            "event_id": f"HN-AISS-DEMO-SEQ-{i:03d}",
            "created_at_utc": f"2026-08-18T01:{i:02d}:00Z",
            "device_name": "Danmini_Doorbell" if i % 2 == 0 else "Ecobee_Thermostat",
            "final_action": "MONITOR" if i < 10 else "BLOCK_CONTAIN",
        })

    items, total = store.list_events(limit=5, offset=0)
    assert len(items) == 5
    assert total == 15

    # Filter by device
    items_dan, total_dan = store.list_events(device="Danmini_Doorbell")
    assert total_dan == 8

    # Filter by action
    items_block, total_block = store.list_events(final_action="BLOCK_CONTAIN")
    assert total_block == 5


def test_event_store_limit_offset_validation(tmp_path):
    store = SQLiteEventStore(tmp_path / "events.sqlite3")
    with pytest.raises(ValueError, match="limit must be between 1 and 500"):
        store.list_events(limit=0)
    with pytest.raises(ValueError, match="limit must be between 1 and 500"):
        store.list_events(limit=600)
    with pytest.raises(ValueError, match="offset must be >= 0"):
        store.list_events(offset=-1)


# ============================================================================
# 3. REST API ENDPOINTS & ERROR HANDLING
# ============================================================================


def test_api_health_endpoint(api_client):
    resp = api_client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "HEALTHY"
    assert data["mode"] == "OFFLINE_DEMO"
    assert data["action_mode"] == "SIMULATED_OFFLINE"
    assert data["persistence"]["status"] == "HEALTHY"


def test_api_capabilities_endpoint(api_client):
    resp = api_client.get("/v1/runtime/capabilities")
    assert resp.status_code == 200
    data = resp.json()
    assert data["mode"] == "OFFLINE_DEMO"
    assert data["action_mode"] == "SIMULATED_OFFLINE"
    assert data["feature_count"] == 115
    assert data["network_enforcement_available"] is False
    assert data["live_capture_available"] is False
    assert data["context_domain"]["vulnerability_context_v"] == [0, 1]
    assert data["context_domain"]["device_criticality_d"] == [0, 1]


def test_api_list_devices_endpoint(api_client):
    resp = api_client.get("/v1/devices")
    assert resp.status_code == 200
    devices = resp.json()
    assert len(devices) == 9
    assert "Danmini_Doorbell" in devices


def test_api_post_decision_valid_list(api_client, sample_feature_list):
    payload = {
        "device_name": "Danmini_Doorbell",
        "features": sample_feature_list,
        "ae_seed": 42,
        "context_preset": "CTX_HIGH",
        "policy": "all",
        "persist": True,
    }
    resp = api_client.post("/v1/decisions", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["persisted"] is True
    assert data["event_id"] is not None
    assert data["decision_record"]["context"]["composite_risk_r"] == 2


def test_api_post_decision_valid_dict(api_client, sample_feature_dict):
    payload = {
        "device_name": "Danmini_Doorbell",
        "features": sample_feature_dict,
        "ae_seed": 42,
        "context_preset": "CTX_LOW",
        "policy": "P2",
        "persist": True,
    }
    resp = api_client.post("/v1/decisions", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["decision_record"]["selected_policy"] == "P2"
    assert data["decision_record"]["final_action"] == "MONITOR"


def test_api_post_decision_invalid_schema_length(api_client):
    payload = {
        "device_name": "Danmini_Doorbell",
        "features": [0.0] * 50,  # Only 50 features
    }
    resp = api_client.post("/v1/decisions", json=payload)
    assert resp.status_code == 422


def test_api_post_decision_non_numeric_features(api_client):
    payload = {
        "device_name": "Danmini_Doorbell",
        "features": ["invalid_str"] * 115,
    }
    resp = api_client.post("/v1/decisions", json=payload)
    assert resp.status_code == 422


def test_api_post_decision_unknown_device(api_client, sample_feature_list):
    payload = {
        "device_name": "Non_Existent_Device",
        "features": sample_feature_list,
    }
    resp = api_client.post("/v1/decisions", json=payload)
    assert resp.status_code == 422


def test_api_get_event_round_trip(api_client, sample_feature_list):
    post_resp = api_client.post(
        "/v1/decisions",
        json={
            "device_name": "Danmini_Doorbell",
            "features": sample_feature_list,
            "context_preset": "CTX_HIGH",
            "persist": True,
        },
    )
    event_id = post_resp.json()["event_id"]

    get_resp = api_client.get(f"/v1/events/{event_id}")
    assert get_resp.status_code == 200
    record = get_resp.json()
    assert record["event_id"] == event_id
    assert record["context"]["composite_risk_r"] == 2


def test_api_get_unknown_event_returns_404(api_client):
    resp = api_client.get("/v1/events/HN-AISS-DEMO-NONEXISTENT")
    assert resp.status_code == 404


def test_api_events_pagination(api_client, sample_feature_list):
    for _ in range(3):
        api_client.post(
            "/v1/decisions",
            json={
                "device_name": "Danmini_Doorbell",
                "features": sample_feature_list,
                "persist": True,
            },
        )

    list_resp = api_client.get("/v1/events?limit=2&offset=0")
    assert list_resp.status_code == 200
    data = list_resp.json()
    assert len(data["items"]) == 2
    assert data["total_count"] >= 3


# ============================================================================
# 4. PARITY, SAFETY & METRIC ISOLATION
# ============================================================================


def test_b1_engine_equals_b2_service_parity(isolated_service, sample_feature_list):
    """Verifies bit-exact parity between B1 OfflineDecisionEngine and B2 DecisionService."""
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    engine = OfflineDecisionEngine(artifacts=artifacts)

    canonical = GovernedContractLoader.FROZEN_115_FEATURE_NAMES
    df = pd.DataFrame([sample_feature_list], columns=canonical)

    engine_records = engine.evaluate(df, v=1, d=1, policy="all")
    e_rec = engine_records[0]

    req = DecisionRequest(
        device_name="Danmini_Doorbell",
        features=sample_feature_list,
        ae_seed=42,
        context_preset="CTX_HIGH",
        policy="all",
        persist=False,
    )
    service_resp = isolated_service.evaluate_and_record(req)
    s_rec = service_resp.decision_record

    # Assert exact scientific fields parity
    assert e_rec["detector_results"]["isolation_forest"]["score"] == s_rec["detector_results"]["isolation_forest"]["score"]
    assert e_rec["detector_results"]["autoencoder"]["score"] == s_rec["detector_results"]["autoencoder"]["score"]
    assert e_rec["detector_results"]["detector_consensus"]["c"] == s_rec["detector_results"]["detector_consensus"]["c"]
    assert e_rec["policy_decisions"] == s_rec["policy_decisions"]
    assert e_rec["policy_severities"] == s_rec["policy_severities"]
    assert e_rec["final_action"] == s_rec["final_action"]


def test_demo_events_tagged_non_research(isolated_service, sample_feature_list):
    req = DecisionRequest(
        device_name="Danmini_Doorbell",
        features=sample_feature_list,
    )
    resp = isolated_service.evaluate_and_record(req)
    rec = resp.decision_record
    assert rec["record_role"] == "APPLICATION_DEMO_EVENT"
    assert rec["scientific_evidence_role"] == "NOT_PUBLICATION_EXPERIMENT_EVIDENCE"
    assert rec["action_mode"] == "SIMULATED_OFFLINE"
