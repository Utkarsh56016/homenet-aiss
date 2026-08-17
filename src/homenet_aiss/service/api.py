"""FastAPI REST application for HomeNet-AiSS demonstration runtime."""

from __future__ import annotations

import logging
from typing import Any, List, Optional

from fastapi import FastAPI, HTTPException, Query, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from homenet_aiss.demo.artifact_resolver import GOVERNED_DEVICES
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService
from homenet_aiss.service.schemas import (
    DecisionRequest,
    DecisionResponse,
    EventListResponse,
    HealthResponse,
    RuntimeCapabilities,
)

logger = logging.getLogger(__name__)


def create_app(service: DecisionService | None = None) -> FastAPI:
    """Factory creating configured FastAPI application instance."""
    app_service = service or DecisionService()

    app = FastAPI(
        title="HomeNet-AiSS Offline Capstone Demonstration API",
        version="0.1.0",
        description="Local REST API for inspecting offline IoT anomaly detection and response decisions. ACTION_MODE is strictly SIMULATED_OFFLINE.",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # --- Error Handlers (Sanitized, no path/traceback leakage) ---

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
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

    # --- Routes ---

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

    @app.get(
        "/v1/devices",
        response_model=list[str],
        summary="List Governed IoT Devices",
        tags=["System"],
    )
    def list_devices() -> list[str]:
        """Returns the list of 9 governed IoT device identifiers."""
        return list(GOVERNED_DEVICES)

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
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err)) from err
        except Exception as err:
            logger.exception("Decision evaluation failed")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Demonstration decision evaluation failed internally.",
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
