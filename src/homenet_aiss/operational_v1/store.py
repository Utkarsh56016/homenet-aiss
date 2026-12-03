"""Separate durable store for LIVE_OPERATIONAL_V1 engineering records."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


class OperationalEventStore:
    """Atomic, idempotent SQLite persistence isolated from frozen demo events."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path).resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS operational_events (
                    event_id TEXT PRIMARY KEY,
                    created_at_utc TEXT NOT NULL,
                    source_label TEXT NOT NULL,
                    record_json TEXT NOT NULL
                )"""
            )

    def _connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=FULL")
        return conn

    def append(self, record: dict[str, Any]) -> str:
        event_id = record.get("event_id")
        if not isinstance(event_id, str) or not event_id.startswith("HN-AISS-OPS-"):
            raise ValueError("operational event_id must start with HN-AISS-OPS-")
        if record.get("source_label") != "LIVE_PACKET_OBSERVATION":
            raise ValueError("operational source_label is invalid")
        if record.get("action_mode") != "SIMULATED_OFFLINE":
            raise ValueError("operational records are simulated-only")
        if record.get("enforcement_status") != "NOT_AUTHORIZED":
            raise ValueError("operational enforcement must remain NOT_AUTHORIZED")
        encoded = json.dumps(record, sort_keys=True, separators=(",", ":"))
        with self._connection() as conn:
            row = conn.execute("SELECT record_json FROM operational_events WHERE event_id=?", (event_id,)).fetchone()
            if row is not None:
                if row["record_json"] != encoded:
                    raise ValueError("operational event id reused with different content")
                return event_id
            conn.execute(
                "INSERT INTO operational_events(event_id, created_at_utc, source_label, record_json) VALUES(?,?,?,?)",
                (event_id, record.get("created_at_utc", ""), record["source_label"], encoded),
            )
        return event_id

    def get(self, event_id: str) -> dict[str, Any] | None:
        with self._connection() as conn:
            row = conn.execute("SELECT record_json FROM operational_events WHERE event_id=?", (event_id,)).fetchone()
        return json.loads(row["record_json"]) if row is not None else None

    def list(self, *, limit: int = 100, offset: int = 0) -> tuple[list[dict[str, Any]], int]:
        if not 1 <= limit <= 500 or offset < 0:
            raise ValueError("invalid operational event pagination")
        with self._connection() as conn:
            total = int(conn.execute("SELECT COUNT(*) FROM operational_events").fetchone()[0])
            rows = conn.execute(
                "SELECT record_json FROM operational_events ORDER BY created_at_utc DESC, event_id DESC LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()
        return [json.loads(row["record_json"]) for row in rows], total

    def health(self) -> dict[str, Any]:
        try:
            with self._connection() as conn:
                count = int(conn.execute("SELECT COUNT(*) FROM operational_events").fetchone()[0])
            return {"status": "HEALTHY", "backend": "sqlite", "event_count": count, "writable": True}
        except Exception:
            return {"status": "UNHEALTHY", "backend": "sqlite", "event_count": 0, "writable": False}
