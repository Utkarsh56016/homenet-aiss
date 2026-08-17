"""CLI runner for HomeNet-AiSS demonstration REST API server."""

from __future__ import annotations

import argparse
import sys
import uvicorn

from homenet_aiss.service.api import create_app
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService


def main(argv: list[str] | None = None) -> int:
    """Main CLI server entry point."""
    parser = argparse.ArgumentParser(
        description="HomeNet-AiSS Demonstration REST API Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Server bind address (default: 127.0.0.1 for local isolation).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Server bind port (default: 8000).",
    )
    parser.add_argument(
        "--db-path",
        type=str,
        default=None,
        help="Path to SQLite events database file.",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="info",
        choices=["debug", "info", "warning", "error"],
        help="Log level (default: info).",
    )

    args = parser.parse_args(argv)

    config = ApplicationConfig.from_env()
    if args.db_path:
        from pathlib import Path
        config = ApplicationConfig(
            runtime_dir=Path(args.db_path).parent,
            db_path=Path(args.db_path),
            server_host=args.host,
            server_port=args.port,
            log_level=args.log_level.upper(),
        )

    service = DecisionService(config=config)
    app = create_app(service=service)

    print(f"Starting HomeNet-AiSS Demonstration REST API on http://{args.host}:{args.port}")
    print(f"Database Path: {config.db_path}")
    print("Mode: OFFLINE_DEMO | Action Mode: SIMULATED_OFFLINE")
    print("Interactive Documentation: http://{}:{}/docs".format(args.host, args.port))

    uvicorn.run(app, host=args.host, port=args.port, log_level=args.log_level)
    return 0


if __name__ == "__main__":
    sys.exit(main())
