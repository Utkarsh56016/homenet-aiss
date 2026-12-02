"""FastAPI REST application and static web console for HomeNet-AiSS demonstration runtime."""

from __future__ import annotations

import logging
import os
import sqlite3
import stat
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from fastapi import FastAPI, HTTPException, Query, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from homenet_aiss.data.schema_verifier import SchemaVerifier
from homenet_aiss.demo.artifact_resolver import GOVERNED_DEVICES
from homenet_aiss.demo.fixture_loader import DemoFixtureLoader
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService
from homenet_aiss.service.schemas import (
    PolicySimulationRequest,
    DecisionRequest,
    DecisionResponse,
    DemoRunRequest,
    EventListResponse,
    HealthResponse,
    RuntimeCapabilities,
)

logger = logging.getLogger(__name__)


def shadow_snapshot(configured: str | None, schema: str, latest: Callable[[Path], list[dict]]) -> dict:
    result = {"mode": "LAB_LIVE_MODEL_EXPERIMENTAL", "schema": schema,
              "policy": "SHADOW_NO_ACTION", "status": "NOT_AVAILABLE", "items": []}
    if not configured:
        return result
    path = Path(configured)
    try:
        if not path.is_absolute() or path.resolve() != path or not path.is_relative_to(Path.home().resolve()):
            raise ValueError("invalid shadow store path")
        parent = path.parent.stat()
        info = path.stat()
        if (parent.st_uid != os.getuid() or parent.st_mode & 0o022
                or info.st_uid != os.getuid() or info.st_mode & 0o022
                or info.st_nlink != 1 or not stat.S_ISREG(info.st_mode)):
            raise ValueError("untrusted shadow store")
        items = latest(path)
        if any(
            not isinstance(row, dict) or row.get("schema") != schema
            or row.get("mode") != result["mode"] or row.get("policy") != result["policy"]
            or row.get("source") not in ("PCAP_REPLAY", "LIVE_CAPTURE_FILE")
            for row in items
        ):
            raise ValueError("invalid shadow source provenance")
        if items:
            result.update(status="AVAILABLE", items=items)
    except FileNotFoundError:
        pass
    except (OSError, ValueError, RuntimeError, sqlite3.Error):
        result["status"] = "ERROR"
    return result


def create_app(service: DecisionService | None = None) -> FastAPI:
    """Factory creating configured FastAPI application instance."""
    app_service = service or DecisionService()
    fixture_loader = DemoFixtureLoader()

    app = FastAPI(
        title="HomeNet-AiSS Offline Capstone Demonstration API & Web Console",
        version="0.1.0",
        description="Local REST API and telemetry web console for inspecting offline IoT anomaly detection and response decisions. ACTION_MODE is strictly SIMULATED_OFFLINE.",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    static_dir = Path(__file__).resolve().parent / "static"
    if static_dir.is_dir():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    # --- Error Handlers (Sanitized, no path/traceback leakage) ---

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        headers = {}
        if request.url.path in {"/v1/decisions", "/v1/demo/run"}:
            correlation = "HN-AISS-INVALID-" + uuid.uuid4().hex
            recorded = app_service.record_failure(correlation, "NONE", "REQUEST_VALIDATION")
            headers = {"X-Correlation-ID": correlation, "X-Failure-Recorded": str(recorded).lower()}
        sanitized_details = [
            {
                "loc": [str(x) for x in err.get("loc", [])],
                "msg": str(err.get("msg", "")),
                "type": str(err.get("type", "")),
            }
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            headers=headers,
            content={
                "error": "RequestValidationError",
                "message": "Invalid request schema or parameters",
                "details": sanitized_details,
                "mode": "OFFLINE_DEMO",
                "action_mode": "SIMULATED_OFFLINE",
            },
        )

    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "BadRequest",
                "message": str(exc),
                "mode": "OFFLINE_DEMO",
                "action_mode": "SIMULATED_OFFLINE",
            },
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        logger.exception("Internal service error during request processing")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "InternalServerError",
                "message": "An error occurred while evaluating the demonstration decision.",
                "mode": "OFFLINE_DEMO",
                "action_mode": "SIMULATED_OFFLINE",
            },
        )

    # --- Web Console Route ---

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def get_console():
        """Serves the HomeNet-AiSS Capstone Web Operations Console."""
        index_html = static_dir / "index.html"
        if index_html.is_file():
            return FileResponse(str(index_html), media_type="text/html")
        return HTMLResponse(
            "<!DOCTYPE html><html><body><h3>HomeNet-AiSS API Active</h3><p>Console assets not installed.</p></body></html>"
        )

    def failure_headers(err: Exception) -> dict[str, str]:
        correlation = getattr(err, "correlation_id", None)
        if correlation is None:
            correlation = "HN-AISS-INVALID-" + uuid.uuid4().hex
            recorded = app_service.record_failure(correlation, "NONE", "INPUT_PREPARATION")
        else:
            recorded = getattr(err, "failure_recorded", False)
        return {"X-Correlation-ID": correlation, "X-Failure-Recorded": str(recorded).lower()}

    @app.get("/v1/lab/observation", tags=["Lab Observation"])
    def lab_observation():
        """Read only the evidence file selected in the operator environment."""
        from homenet_aiss.service.live_observer import snapshot, supervisor_snapshot
        monitored = os.getenv("HOMENET_AISS_MONITOR_ROOT")
        if monitored:
            health, source = supervisor_snapshot(monitored)
            result = snapshot(str(source) if source else None, "capture.jsonl")
            result.update(origin="SUPERVISED_CAPTURE", monitor_status=health["status"])
            if source is None and health["status"] in {"STALE", "ERROR", "FAILED"}:
                result["status"] = health["status"]
            return result
        result = snapshot(os.getenv("HOMENET_AISS_OBSERVER_ROOT"), os.getenv("HOMENET_AISS_OBSERVER_FILE"))
        result["origin"] = ("ARCHIVED_CAPTURE" if os.getenv("HOMENET_AISS_OBSERVER_ARCHIVED") == "1"
                            else "OPERATOR_CAPTURE_LOG")
        return result

    @app.get("/v1/lab/monitoring", tags=["Lab Observation"])
    def lab_monitoring():
        """Expose persisted supervisor health without starting or controlling capture."""
        from homenet_aiss.service.live_observer import supervisor_snapshot
        result, _ = supervisor_snapshot(os.getenv("HOMENET_AISS_MONITOR_ROOT"))
        return result

    @app.get("/v1/lab/shadow", tags=["Lab Shadow"])
    def lab_shadow():
        """Read stored experimental V1 results."""
        from homenet_aiss.lab_live.shadow import latest
        return shadow_snapshot(os.getenv("HOMENET_AISS_LAB_SHADOW_DB"), "LAB_WINDOW_V1", latest)

    @app.get("/v1/lab/shadow-v2", tags=["Lab Shadow"])
    def lab_shadow_v2():
        """Read stored experimental V2 results."""
        from homenet_aiss.lab_live.v2_shadow import latest
        return shadow_snapshot(os.getenv("HOMENET_AISS_LAB_V2_DB"), "LAB_WINDOW_V2", latest)

    @app.get("/v1/lab/enforcement", tags=["Lab Evidence"])
    def lab_enforcement():
        """Serve a reviewed historical result and the separate production gate."""
        return {
            "production": {
                "status": "NOT_AVAILABLE",
                "authorization": "NOT_AUTHORIZED",
            },
            "qualification": {
                "source": "R3_2C_DISPOSABLE_KERNEL_EVIDENCE",
                "scope": "DISPOSABLE_NAMESPACES_ONLY",
                "result": "QUALIFICATION_PASS",
                "run_id": "HN-AISS-R3-2C-20261202-c914fcca5c",
                "code_commit": "fcafbae93c71e868f65553329e7c9fc6c5f6f1f4",
                "finished_utc": "2026-12-02T13:46:19.825465+00:00",
                "manifest_sha256": "ccb79ff5893a5cb2617561f3f97e1582cfc8f8bfde6ab6e86276a844cb095e99",
                "echo_replies": {"before": 3, "during": 0, "after_expiry": 3},
                "owned_removal_verified": True,
                "production_worker": "NOT_USED",
            },
        }

    # --- API Routes ---

    @app.get(
        "/health",
        response_model=HealthResponse,
        summary="Service Health Status",
        tags=["System"],
    )
    def get_health() -> HealthResponse:
        """Returns sanitized health status of demonstration service and persistence backend."""
        return app_service.health()

    @app.get(
        "/v1/runtime/capabilities",
        response_model=RuntimeCapabilities,
        summary="Runtime Capabilities Specification",
        tags=["System"],
    )
    def get_capabilities() -> RuntimeCapabilities:
        """Returns immutable specification of supported devices, seeds, policies, and context domain."""
        return app_service.get_capabilities()

    @app.post("/v1/demo/policy-simulation", tags=["Demo Fixtures"])
    def policy_simulation(req: PolicySimulationRequest):
        """Evaluate hypothetical decisions without loading models or claiming inference."""
        from homenet_aiss.policies.evaluator import evaluate_p0, evaluate_p1, evaluate_p2
        agreement = int(req.if_decision == req.ae_decision)
        if req.idempotency_key and not req.persist:
            raise ValueError("idempotency_key requires persist=true")
        run_id = "HN-AISS-POLICY-" + uuid.uuid4().hex
        record = {"mode": "POLICY_SIMULATION", "input_source": "HYPOTHETICAL",
                "simulation_id": run_id, "correlation_id": "HN-AISS-SIMTRACE-" + uuid.uuid4().hex,
                "created_at_utc": datetime.now(timezone.utc).isoformat(),
                "model_scores": None, "action_mode": "SIMULATED_OFFLINE",
                "if_decision": req.if_decision, "ae_decision": req.ae_decision,
                "agreement": agreement, "vulnerability": req.vulnerability,
                "importance": req.importance, "risk": req.vulnerability + req.importance,
                "policy_decisions": {"P0": evaluate_p0(req.if_decision).name,
                    "P1": evaluate_p1(req.if_decision, req.vulnerability, req.importance).name,
                    "P2": evaluate_p2(req.if_decision, req.vulnerability, req.importance, agreement).name},
                "persisted": req.persist}
        if req.persist:
            inputs = req.model_dump(exclude={"idempotency_key", "persist"})
            return app_service.event_store.save_simulation(record, inputs, req.idempotency_key)
        return record

    @app.get("/v1/demo/policy-simulations", tags=["Events"])
    def list_policy_simulations(correlation_id: str | None = None,
                                limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)):
        items, total = app_service.event_store.list_simulations(correlation_id, limit, offset)
        return {"items": items, "total_count": total, "limit": limit, "offset": offset}

    @app.get("/v1/failures", tags=["Events"])
    def list_failures(correlation_id: str | None = None,
                      limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)):
        items, total = app_service.event_store.list_failures(correlation_id, limit, offset)
        return {"items": items, "total_count": total, "limit": limit, "offset": offset}

    @app.get("/v1/stages", tags=["Events"])
    def list_stages(correlation_id: str | None = None, stage: str | None = None,
                    limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0)):
        """List completed offline stages; old decisions are not backfilled."""
        items, total = app_service.event_store.list_stages(correlation_id, stage, limit, offset)
        return {"items": items, "total_count": total, "limit": limit, "offset": offset}

    @app.get(
        "/v1/devices",
        response_model=list[str],
        summary="List Governed IoT Devices",
        tags=["System"],
    )
    def list_devices() -> list[str]:
        """Returns the list of 9 governed IoT device identifiers."""
        return list(GOVERNED_DEVICES)

    @app.get(
        "/v1/demo/fixtures",
        response_model=list[dict[str, Any]],
        summary="List Governed Demonstration Fixtures",
        tags=["Demo Fixtures"],
    )
    def list_fixtures() -> list[dict[str, Any]]:
        """Returns metadata for the available governed demonstration fixtures."""
        try:
            fixture = fixture_loader.load()
            return [
                {
                    "fixture_id": fixture.fixture_id,
                    "device": fixture.device,
                    "row_count": fixture.row_count,
                    "feature_count": fixture.feature_count,
                    "role": fixture.role,
                    "scientific_evidence_role": fixture.scientific_evidence_role,
                }
            ]
        except Exception as err:
            logger.error("Failed to load demo fixtures: %s", err)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to load demo fixtures.") from err

    @app.post(
        "/v1/decisions",
        response_model=DecisionResponse,
        summary="Evaluate Traffic Vector Decision",
        tags=["Decisions"],
    )
    def evaluate_decision(req: DecisionRequest) -> DecisionResponse:
        """Evaluates a 115-feature IoT traffic record and optionally persists the decision event."""
        try:
            return app_service.evaluate_and_record(req)
        except ValueError as err:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err), headers=failure_headers(err)) from err
        except Exception as err:
            logger.exception("Decision evaluation failed")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Demonstration decision evaluation failed internally.",
                headers=failure_headers(err),
            ) from err

    @app.post(
        "/v1/demo/run",
        response_model=DecisionResponse,
        summary="Run Governed Demo Fixture Decision",
        tags=["Decisions"],
    )
    def run_demo_fixture(req: DemoRunRequest) -> DecisionResponse:
        """Runs a demonstration decision evaluation using the verified governed sample fixture."""
        try:
            fixture = fixture_loader.load()
            if req.device_name is not None and req.device_name != fixture.device:
                raise ValueError(
                    f"Mismatched device '{req.device_name}'. Built-in demo fixture '{fixture.fixture_id}' is bound to '{fixture.device}'."
                )

            features_list = fixture.get_row(req.row_index)

            decision_req = DecisionRequest(
                device_name=fixture.device,
                features=features_list,
                schema_header_sha256=SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256,
                ae_seed=req.ae_seed,
                context_preset=req.context_preset,
                vulnerability_context=req.vulnerability_context,
                device_criticality=req.device_criticality,
                policy=req.policy,
                persist=req.persist,
                source_identifier=f"{fixture.fixture_id}:row:{req.row_index}",
            )
            return app_service.evaluate_and_record(decision_req)
        except ValueError as err:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err), headers=failure_headers(err)) from err
        except Exception as err:
            logger.exception("Demo fixture run failed")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Demonstration evaluation on built-in fixture failed.",
                headers=failure_headers(err),
            ) from err

    @app.get(
        "/v1/events",
        response_model=EventListResponse,
        summary="List Persisted Demonstration Events",
        tags=["Events"],
    )
    def list_events(
        limit: int = Query(50, ge=1, le=500, description="Max records to return"),
        offset: int = Query(0, ge=0, description="Offset for pagination"),
        device: str | None = Query(None, description="Filter by device name"),
        final_action: str | None = Query(None, description="Filter by simulated final action"),
    ) -> EventListResponse:
        """Retrieves paginated demonstration decision events with optional filtering."""
        if device is not None and device not in GOVERNED_DEVICES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown filter device '{device}'. Must be one of {GOVERNED_DEVICES}",
            )
        if final_action is not None and final_action not in ("MONITOR", "RATE_LIMIT", "BLOCK_CONTAIN"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown filter final_action '{final_action}'. Must be in ('MONITOR', 'RATE_LIMIT', 'BLOCK_CONTAIN')",
            )
        return app_service.list_events(limit=limit, offset=offset, device=device, final_action=final_action)

    @app.get(
        "/v1/events/{event_id}",
        response_model=dict[str, Any],
        summary="Get Demonstration Event Detail",
        tags=["Events"],
    )
    def get_event(event_id: str) -> dict[str, Any]:
        """Retrieves exact persisted demonstration decision record by event ID."""
        event = app_service.get_event(event_id)
        if event is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Demonstration event '{event_id}' not found.",
            )
        return event

    return app


app = create_app()
