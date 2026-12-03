"""Torch-free FastAPI app for the LIVE_OPERATIONAL_V1 rootless runtime.

The historical offline API remains in ``service.api`` and keeps its frozen
artifact behavior.  This app exposes only operational telemetry and therefore
cannot load, score, or mutate frozen IF/AE artifacts.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, HTMLResponse

from homenet_aiss.operational_v1.store import OperationalEventStore


def create_operational_app(runtime_dir: Path | str = "runtime_data") -> FastAPI:
    root = Path(runtime_dir).resolve()
    store = OperationalEventStore(root / "operational_events.sqlite3")
    app = FastAPI(
        title="HomeNet-AiSS LIVE_OPERATIONAL_V1 Runtime",
        version="LIVE_OPERATIONAL_V1",
        description="Rootless operational observation telemetry; enforcement is unavailable.",
    )
    static_dir = Path(__file__).resolve().parent / "static"
    if static_dir.is_dir():
        from fastapi.staticfiles import StaticFiles

        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    @app.get("/", response_class=HTMLResponse, response_model=None, include_in_schema=False)
    def console() -> Any:
        index = static_dir / "index.html"
        return FileResponse(str(index), media_type="text/html") if index.is_file() else HTMLResponse("LIVE_OPERATIONAL_V1")

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            **store.health(),
            "status": "HEALTHY",
            "service": "HomeNet-AiSS LIVE_OPERATIONAL_V1 Runtime",
            "mode": "LIVE_OPERATIONAL_V1",
            "action_mode": "SIMULATED_OFFLINE",
        }

    @app.get("/v1/operational/health")
    def operational_health() -> dict[str, Any]:
        return {
            **store.health(),
            "inference_mode": "LIVE_OPERATIONAL_V1",
            "collector_state": "NOT_RUNNING",
            "extractor_state": "READY_FOR_CALLBACKS",
            "model_status": "OPERATOR_ARTIFACT_REQUIRED",
            "qualification_status": "ENGINEERING_ONLY",
            "action_mode": "SIMULATED_OFFLINE",
            "enforcement_status": "NOT_AUTHORIZED",
            "action_executor": "SIMULATED_ACTION_GATEWAY",
            "watchdog_status": "NOT_AUTHORIZED",
        }

    @app.get("/v1/operational/events")
    def operational_events(limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)) -> dict[str, Any]:
        items, total = store.list(limit=limit, offset=offset)
        return {
            "items": items,
            "total_count": total,
            "limit": limit,
            "offset": offset,
            "source_label": "LIVE_PACKET_OBSERVATION",
            "enforcement_status": "NOT_AUTHORIZED",
        }

    @app.get("/v1/operational/actions")
    def operational_actions(limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0)) -> dict[str, Any]:
        """Read-only action lifecycle history; never submits an action."""
        items, total = store.list_action_events(limit=limit, offset=offset)
        return {
            "items": items,
            "total_count": total,
            "limit": limit,
            "offset": offset,
            "execution_mode": "SIMULATED_OFFLINE",
            "enforcement_status": "NOT_AUTHORIZED",
        }

    # The existing console polls these read-only compatibility routes.  They
    # deliberately expose no frozen demo events or governed devices.
    @app.get("/v1/runtime/capabilities")
    def capabilities() -> dict[str, Any]:
        return {
            "mode": "LIVE_OPERATIONAL_V1",
            "action_mode": "SIMULATED_OFFLINE",
            "supported_devices": [],
            "supported_ae_seeds": [],
            "supported_policies": ["LIVE_OPERATIONAL_V1_POLICY_001"],
            "supported_context_presets": [],
            "context_domain": {},
        }

    @app.get("/v1/devices")
    def devices() -> list[str]:
        return []

    @app.get("/v1/events")
    def events(limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)) -> dict[str, Any]:
        return {"items": [], "total_count": 0, "limit": limit, "offset": offset}

    @app.get("/v1/failures")
    def failures(limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)) -> dict[str, Any]:
        return {"items": [], "total_count": 0, "limit": limit, "offset": offset}

    return app


app = create_operational_app()


def main() -> int:
    import uvicorn

    uvicorn.run("homenet_aiss.service.operational_api:app", host="127.0.0.1", port=8000)
    return 0
