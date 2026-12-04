from __future__ import annotations

from datetime import datetime, timedelta, timezone
import threading

from fastapi.testclient import TestClient

from homenet_aiss.operational_v1.metric_history import MetricHistoryStore, derive_counter_rates
from homenet_aiss.service.operational_api import create_operational_app


def _snapshot(submitted: int, processed: int, *, queue: int = 0, kernel: object = "UNKNOWN") -> dict:
    return {
        "counters": {
            "submitted_packets": submitted,
            "processed_packets": processed,
            "application_queue_drops": 0,
        },
        "gauges": {"queue_depth": queue, "queue_high_water": max(queue, 2)},
        "last": {"kernel_drops": kernel},
        "latency": {"event_end_to_end": {"p50_ms": 2.0, "p95_ms": 4.0}},
    }


def test_metric_history_derives_rates_and_preserves_unknown(tmp_path):
    store = MetricHistoryStore(tmp_path / "history.sqlite3", max_rows=100)
    base = datetime.now(timezone.utc)
    for index, value in enumerate((0, 10, 30)):
        store.append_snapshot(_snapshot(value, value - 1, queue=index), runtime_id="R1", source_provenance="ACTUAL_LIVE", session_id="S1", captured_at_utc=(base + timedelta(seconds=index)).isoformat())
    rows = store.list_samples(window_seconds=900)
    rates = derive_counter_rates(rows, "submitted_packets")
    assert [point["value"] for point in rates] == [10.0, 20.0]
    kernel = [row for row in rows if row["metric_name"] == "kernel_drops"][-1]
    assert kernel["validity"] == "UNKNOWN"
    assert kernel["numeric_value"] is None


def test_metric_history_resets_on_counter_rollover_and_session_change(tmp_path):
    store = MetricHistoryStore(tmp_path / "history.sqlite3")
    base = datetime.now(timezone.utc)
    points = ((100, "S1", 0), (120, "S1", 1), (4, "S1", 2), (8, "S2", 3), (18, "S2", 4))
    for value, session, offset in points:
        store.append_snapshot(_snapshot(value, value), runtime_id="R1", source_provenance="ACTUAL_LIVE", session_id=session, captured_at_utc=(base + timedelta(seconds=offset)).isoformat())
    rates = derive_counter_rates(store.list_samples(window_seconds=900), "submitted_packets")
    assert [point["value"] for point in rates] == [20.0, 10.0]


def test_metric_history_retention_is_bounded_and_concurrent_reads_are_safe(tmp_path):
    store = MetricHistoryStore(tmp_path / "history.sqlite3", max_rows=24)
    errors: list[BaseException] = []

    def writer() -> None:
        try:
            for index in range(20):
                store.append_snapshot(_snapshot(index, index), runtime_id="R1", source_provenance="OFFLINE_REPLAY", session_id="S1")
        except BaseException as exc:
            errors.append(exc)

    thread = threading.Thread(target=writer)
    thread.start()
    while thread.is_alive():
        try:
            store.list_samples(window_seconds=900)
        except BaseException as exc:
            errors.append(exc)
    thread.join()
    assert not errors
    assert store.health()["sample_count"] <= 24


def test_operational_history_api_is_read_only_and_source_separated(tmp_path):
    store = MetricHistoryStore(tmp_path / "metrics_history.sqlite3")
    now = datetime.now(timezone.utc).isoformat()
    store.append_snapshot(_snapshot(0, 0), runtime_id="R-LIVE", source_provenance="ACTUAL_LIVE", session_id="S1", captured_at_utc=now)
    client = TestClient(create_operational_app(tmp_path))
    response = client.get("/v1/operational/metrics/history?window_seconds=900&source_provenance=ACTUAL_LIVE")
    assert response.status_code == 200
    payload = response.json()
    assert payload["source_provenance"] == "ACTUAL_LIVE"
    assert payload["retention"]["retention"] == "bounded"
    assert payload["series"]["submitted_packets_per_second"] == []
    assert client.post("/v1/operational/metrics/history").status_code == 405


def test_metric_history_list_samples_returns_newest_when_limited(tmp_path):
    store = MetricHistoryStore(tmp_path / "history.sqlite3", max_rows=500)
    base = datetime.now(timezone.utc)
    for index in range(5):
        store.append_snapshot(
            _snapshot(index * 10, index * 10),
            runtime_id=f"R{index}",
            source_provenance="OFFLINE_REPLAY",
            session_id="S1",
            captured_at_utc=(base + timedelta(seconds=index)).isoformat(),
        )
    # Each snapshot writes 10 rows here (6 base + 1*4 latency); limit=10 must return the newest snapshot R4.
    rows = store.list_samples(window_seconds=300, limit=10)
    assert len(rows) == 10
    assert {row["runtime_id"] for row in rows} == {"R4"}
    assert [row["sample_sequence"] for row in rows] == sorted(row["sample_sequence"] for row in rows)
