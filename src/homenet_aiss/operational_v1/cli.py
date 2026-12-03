"""Rootless LIVE_OPERATIONAL_V1 rehearsal command.

The command intentionally accepts fixture replay only. A live capture command
requires a separately reviewed operator procedure and is not exposed here.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.operational_v1.contracts import FEATURE_NAMES
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.store import OperationalEventStore


def _fixture_packet(index: int) -> PacketMetadata:
    stamp = datetime(2026, 12, 4, tzinfo=timezone.utc).timestamp() + index
    timestamp = datetime.fromtimestamp(stamp, timezone.utc).isoformat()
    return PacketMetadata(
        capture_session_id="HN-AISS-OPS-FIXTURE-001",
        timestamp_utc=timestamp,
        interface="fixture0",
        src_mac="02:00:00:00:00:01",
        dst_mac="02:00:00:00:00:02",
        src_ip="10.0.0.1",
        dst_ip="10.0.0.2",
        ip_version=4,
        protocol="ICMP",
        packet_length=96 + index,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the rootless LIVE_OPERATIONAL_V1 fixture rehearsal")
    parser.add_argument("--db", type=Path, default=Path("runtime_data/operational_events.sqlite3"))
    args = parser.parse_args(argv)
    train = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4)]
    validation = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4, 8)]
    detector = OperationalDetector()
    detector.fit(train, validation, dataset_id="CLI_FIXTURE_ONLY")
    pipeline = OperationalPipeline(detector=detector, store=OperationalEventStore(args.db))
    for index in range(3):
        pipeline.ingest(_fixture_packet(index))
    records = pipeline.flush()
    print(f"LIVE_OPERATIONAL_V1 fixture records={len(records)} db={args.db}")
    print("action_mode=SIMULATED_OFFLINE enforcement_status=NOT_AUTHORIZED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
