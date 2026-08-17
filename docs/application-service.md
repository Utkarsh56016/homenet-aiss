# HomeNet-AiSS Application Service & REST API

## 1. Architecture & Service Boundary

The HomeNet-AiSS Application Service (`homenet_aiss.service`) wraps the validated Phase B1 demonstration runtime in a clean service layer with durable local SQLite persistence and a FastAPI REST interface.

```
       +--------------------------------------------------------------+
       |                  REST Clients / UI / Future Capture          |
       +------------------------------+-------------------------------+
                                      |
                                      v
       +--------------------------------------------------------------+
       |            FastAPI REST Application (src/homenet_aiss/service) |
       |    GET /health | GET /v1/capabilities | POST /v1/decisions   |
       +------------------------------+-------------------------------+
                                      |
                                      v
       +--------------------------------------------------------------+
       |             DecisionService (Application Layer)              |
       |  - Request Validation & Schema Verification                 |
       |  - Thread-Safe Process-Local Artifact Caching                |
       |  - Event ID Minting (HN-AISS-DEMO-*)                         |
       +--------------+-------------------------------+---------------+
                      |                               |
                      v                               v
       +------------------------------+ +-----------------------------+
       |   SQLiteEventStore           | |   OfflineDecisionEngine     |
       |   (Durable Local DB)         | |   (Phase B1 Engine)         |
       |   runtime_data/demo_events   | |   - TrackAPreprocessor      |
       |                              | |   - TrackAIsolationForest   |
       |                              | |   - TrackAAutoencoder       |
       |                              | |   - Consensus Proxy C       |
       |                              | |   - Policy P0 / P1 / P2     |
       +------------------------------+ +-----------------------------+
```

### Distinction: Research Evidence vs. Demonstration Events
* **Publication-Grade Research Evidence (`experiments/`, `research/results/`):** Produced exclusively by formal, gated scientific experiment runners (`src/homenet_aiss/experiments/`).
* **Application Demonstration Events (`runtime_data/demo_events.sqlite3`):** Produced by the demonstration REST API / CLI for capstone illustration. Every persisted record explicitly carries:
  ```json
  "record_role": "APPLICATION_DEMO_EVENT",
  "scientific_evidence_role": "NOT_PUBLICATION_EXPERIMENT_EVIDENCE",
  "mode": "OFFLINE_DEMO",
  "action_mode": "SIMULATED_OFFLINE"
  ```

---

## 2. Safety & Network Boundary

> [!IMPORTANT]
> **Action Mode: `SIMULATED_OFFLINE`**
> The demonstration REST API is strictly an offline evaluation and decision-inspection interface.
> - Default server bind: `127.0.0.1` (localhost only).
> - Actions (`MONITOR`, `RATE_LIMIT`, `BLOCK_CONTAIN`) are emitted as symbolic data and stored in the demonstration event store.
> - The service contains **zero** live packet capture or network enforcement capabilities (`iptables`, `nftables`, `tc`, VLAN modifications).

---

## 3. Server Startup & CLI

Start the local REST API server via the entry point or Python module:

```bash
# Using installed entry point:
homenet-aiss-api --host 127.0.0.1 --port 8000

# Using Python module invocation:
python -m homenet_aiss.service --host 127.0.0.1 --port 8000
```

### Environment Configuration
| Environment Variable | Description | Default |
|---|---|---|
| `HOMENET_AISS_RUNTIME_DIR` | Directory for application runtime storage | `<repo_root>/runtime_data` |
| `HOMENET_AISS_DB_PATH` | Full path to SQLite events database | `<runtime_dir>/demo_events.sqlite3` |
| `HOMENET_AISS_SERVER_HOST` | REST API bind address | `127.0.0.1` |
| `HOMENET_AISS_SERVER_PORT` | REST API bind port | `8000` |
| `HOMENET_AISS_LOG_LEVEL` | Python logging level | `INFO` |

---

## 4. REST API Endpoints

### 4.1 `GET /health`
Returns service and persistence health status.

**Response (200 OK):**
```json
{
  "status": "HEALTHY",
  "service": "HomeNet-AiSS Demonstration Decision Service",
  "version": "0.1.0",
  "mode": "OFFLINE_DEMO",
  "action_mode": "SIMULATED_OFFLINE",
  "persistence": {
    "status": "HEALTHY",
    "backend": "sqlite",
    "event_count": 42,
    "db_path": ".../runtime_data/demo_events.sqlite3"
  }
}
```

### 4.2 `GET /v1/runtime/capabilities`
Returns immutable runtime capabilities and context constraints.

**Response (200 OK):**
```json
{
  "mode": "OFFLINE_DEMO",
  "action_mode": "SIMULATED_OFFLINE",
  "supported_devices": ["Danmini_Doorbell", "Ecobee_Thermostat", "..."],
  "supported_ae_seeds": [42, 1337, 2026, 7, 99],
  "supported_policies": ["P0", "P1", "P2", "all"],
  "supported_context_presets": ["CTX_LOW", "CTX_HIGH"],
  "context_domain": {
    "vulnerability_context_v": [0, 1],
    "device_criticality_d": [0, 1],
    "composite_risk_r": [0, 1, 2]
  },
  "feature_count": 115,
  "schema_header_sha256": "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983",
  "available_actions": ["MONITOR", "RATE_LIMIT", "BLOCK_CONTAIN"],
  "network_enforcement_available": false,
  "live_capture_available": false
}
```

### 4.3 `GET /v1/devices`
Returns the 9 governed IoT device identifiers.

### 4.4 `POST /v1/decisions`
Evaluates one 115-feature IoT traffic record and optionally persists the decision.

**Request Body Example:**
```json
{
  "device_name": "Danmini_Doorbell",
  "features": [0.0, 0.0, 0.0, "... (115 floats)"],
  "ae_seed": 42,
  "context_preset": "CTX_HIGH",
  "policy": "all",
  "persist": true,
  "source_identifier": "demo-evaluator-session-01"
}
```

**Response (200 OK):**
```json
{
  "event_id": "HN-AISS-DEMO-20260818032000-a1b2c3d4",
  "persisted": true,
  "decision_record": {
    "schema_version": "1.0.0",
    "mode": "OFFLINE_DEMO",
    "action_mode": "SIMULATED_OFFLINE",
    "record_role": "APPLICATION_DEMO_EVENT",
    "scientific_evidence_role": "NOT_PUBLICATION_EXPERIMENT_EVIDENCE",
    "event_id": "HN-AISS-DEMO-20260818032000-a1b2c3d4",
    "created_at_utc": "2026-08-18T03:20:00.123456+00:00",
    "device_name": "Danmini_Doorbell",
    "detector_results": {
      "isolation_forest": { "score": 0.339593, "threshold": 0.682872, "anomaly_decision": 0 },
      "autoencoder": { "seed": 42, "score": 0.000393, "threshold": 0.285892, "anomaly_decision": 0 },
      "detector_consensus": { "c": 1, "agreement": true, "semantic_role": "uncalibrated_model_agreement_reliability_proxy" }
    },
    "context": {
      "vulnerability_score_v": 1,
      "device_criticality_d": 1,
      "composite_risk_r": 2,
      "preset": "CTX_HIGH"
    },
    "policy_decisions": { "P0": "MONITOR", "P1": "MONITOR", "P2": "MONITOR" },
    "policy_severities": { "P0": 0, "P1": 0, "P2": 0 },
    "selected_policy": "all",
    "final_action": "MONITOR"
  },
  "service_metadata": {
    "mode": "OFFLINE_DEMO",
    "action_mode": "SIMULATED_OFFLINE",
    "service": "HomeNet-AiSS Decision Service"
  }
}
```

### 4.5 `GET /v1/events`
Query paginated demonstration decision records.
* Parameters: `limit` (default 50, max 500), `offset` (default 0), `device` (optional), `final_action` (optional).

### 4.6 `GET /v1/events/{event_id}`
Returns exact persisted demonstration record for the specified `event_id` (404 if not found).
