"""Durable local event store for HomeNet-AiSS demonstration decision events."""

from __future__ import annotations

import json
import sqlite3
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class EventStore(ABC):
    """Abstract interface for demonstration event persistence."""

    @abstractmethod
    def append_event(self, event_record: dict[str, Any]) -> str:
        """Appends one demonstration decision event atomically."""
        pass

    @abstractmethod
    def get_event(self, event_id: str) -> dict[str, Any] | None:
        """Retrieves one demonstration decision event by identifier."""
        pass

    @abstractmethod
    def list_events(
        self,
        limit: int = 50,
        offset: int = 0,
        device: str | None = None,
        final_action: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        """Lists events with pagination and optional filtering, returning (items, total_count)."""
        pass

    @abstractmethod
    def count_events(self, device: str | None = None, final_action: str | None = None) -> int:
        """Counts stored demonstration events matching optional filter criteria."""
        pass

    @abstractmethod
    def health(self) -> dict[str, Any]:
        """Returns persistence backend health status."""
        pass


class SQLiteEventStore(EventStore):
    """SQLite-backed durable local demonstration event persistence."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path).resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Creates a thread-safe connection configured with WAL journaling."""
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")
        return conn

    def _init_db(self) -> None:
        """Initializes tables and indexes."""
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS demo_events (
                    event_id TEXT PRIMARY KEY,
                    created_at_utc TEXT NOT NULL,
                    device_name TEXT NOT NULL,
                    ae_seed INTEGER NOT NULL,
                    final_action TEXT NOT NULL,
                    schema_version TEXT NOT NULL,
                    record_json TEXT NOT NULL
                );
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_demo_events_created ON demo_events (created_at_utc);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_demo_events_device ON demo_events (device_name);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_demo_events_action ON demo_events (final_action);"
            )

    def append_event(self, event_record: dict[str, Any]) -> str:
        """Appends one demonstration decision event atomically."""
        event_id = event_record.get("event_id")
        if not event_id:
            raise ValueError("Event record must contain a non-empty 'event_id'")

        created_at = event_record.get("created_at_utc", "")
        device_name = event_record.get("device_name", "")
        ae_seed = int(event_record.get("detector_results", {}).get("autoencoder", {}).get("seed", 42))
        final_action = event_record.get("final_action", "")
        schema_version = event_record.get("schema_version", "1.0.0")
        record_json = json.dumps(event_record, sort_keys=True)

        with self._get_connection() as conn:
            try:
                conn.execute(
                    """
                    INSERT INTO demo_events (
                        event_id, created_at_utc, device_name, ae_seed,
                        final_action, schema_version, record_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        event_id,
                        created_at,
                        device_name,
                        ae_seed,
                        final_action,
                        schema_version,
                        record_json,
                    ),
                )
                conn.commit()
            except sqlite3.IntegrityError as err:
                raise ValueError(f"Event with ID '{event_id}' already exists: {err}") from err

        return event_id

    def get_event(self, event_id: str) -> dict[str, Any] | None:
        """Retrieves one demonstration decision event by identifier."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT record_json FROM demo_events WHERE event_id = ?;", (event_id,)
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return json.loads(row["record_json"])

    def list_events(
        self,
        limit: int = 50,
        offset: int = 0,
        device: str | None = None,
        final_action: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        """Lists events with pagination and optional filtering, returning (items, total_count)."""
        if limit < 1 or limit > 500:
            raise ValueError(f"limit must be between 1 and 500, got {limit}")
        if offset < 0:
            raise ValueError(f"offset must be >= 0, got {offset}")

        where_clauses: list[str] = []
        params: list[Any] = []

        if device:
            where_clauses.append("device_name = ?")
            params.append(device)
        if final_action:
            where_clauses.append("final_action = ?")
            params.append(final_action)

        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

        with self._get_connection() as conn:
            # Get total count
            count_cursor = conn.execute(f"SELECT COUNT(*) AS total FROM demo_events {where_sql};", params)
            total = count_cursor.fetchone()["total"]

            # Query page
            query_sql = f"""
                SELECT record_json FROM demo_events
                {where_sql}
                ORDER BY created_at_utc DESC, event_id DESC
                LIMIT ? OFFSET ?;
            """
            cursor = conn.execute(query_sql, params + [limit, offset])
            rows = cursor.fetchall()
            items = [json.loads(r["record_json"]) for r in rows]

        return items, total

    def count_events(self, device: str | None = None, final_action: str | None = None) -> int:
        """Counts stored demonstration events matching optional filter criteria."""
        where_clauses: list[str] = []
        params: list[Any] = []

        if device:
            where_clauses.append("device_name = ?")
            params.append(device)
        if final_action:
            where_clauses.append("final_action = ?")
            params.append(final_action)

        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

        with self._get_connection() as conn:
            cursor = conn.execute(f"SELECT COUNT(*) AS total FROM demo_events {where_sql};", params)
            return int(cursor.fetchone()["total"])

    def health(self) -> dict[str, Any]:
        """Returns persistence backend health status."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) AS total FROM demo_events;")
                count = cursor.fetchone()["total"]
            return {
                "status": "HEALTHY",
                "backend": "sqlite",
                "event_count": count,
                "db_path": str(self.db_path),
            }
        except Exception as err:
            return {
                "status": "UNHEALTHY",
                "backend": "sqlite",
                "error": str(err),
                "db_path": str(self.db_path),
            }
