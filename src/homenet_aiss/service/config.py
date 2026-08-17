"""Application and service configuration for HomeNet-AiSS runtime."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ApplicationConfig:
    """Configuration settings for local demonstration service and persistence."""

    runtime_dir: Path
    db_path: Path
    server_host: str = "127.0.0.1"
    server_port: int = 8000
    log_level: str = "INFO"

    @classmethod
    def from_env(cls, repo_root: Path | str | None = None) -> ApplicationConfig:
        """Loads configuration with environment variable overrides."""
        if repo_root is None:
            root = Path(__file__).resolve().parents[3]
        else:
            root = Path(repo_root).resolve()

        runtime_dir_env = os.getenv("HOMENET_AISS_RUNTIME_DIR")
        if runtime_dir_env:
            runtime_dir = Path(runtime_dir_env).resolve()
        else:
            runtime_dir = root / "runtime_data"

        db_path_env = os.getenv("HOMENET_AISS_DB_PATH")
        if db_path_env:
            db_path = Path(db_path_env).resolve()
        else:
            db_path = runtime_dir / "demo_events.sqlite3"

        server_host = os.getenv("HOMENET_AISS_SERVER_HOST", "127.0.0.1")
        server_port_str = os.getenv("HOMENET_AISS_SERVER_PORT", "8000")
        try:
            server_port = int(server_port_str)
        except ValueError:
            server_port = 8000

        log_level = os.getenv("HOMENET_AISS_LOG_LEVEL", "INFO").upper()

        return cls(
            runtime_dir=runtime_dir,
            db_path=db_path,
            server_host=server_host,
            server_port=server_port,
            log_level=log_level,
        )
