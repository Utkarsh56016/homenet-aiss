#!/usr/bin/env python3
"""Execute one authorized, bounded R3 Stage-A capture inside the receiver namespace."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from homenet_aiss.ingestion.r3_authorization import AuthorizationBundle, PostCreationIdentitySeal, PreCreationApproval
from homenet_aiss.ingestion.r3_stage_a import StageAConfig, StageARunner
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.runtime import OperationalRuntime
from homenet_aiss.operational_v1.store import OperationalEventStore


def _load_bundle(path: Path) -> AuthorizationBundle:
    payload = json.loads(path.read_text(encoding="utf-8"))
    pre_payload = {key: value for key, value in payload["pre_creation"].items() if key != "schema"}
    pre_payload["namespace_names"] = tuple(pre_payload["namespace_names"])
    pre_payload["veth_interfaces"] = tuple(pre_payload["veth_interfaces"])
    pre_payload["private_cidrs"] = tuple(pre_payload["private_cidrs"])
    pre_payload["allowed_commands"] = tuple(tuple(command) for command in pre_payload["allowed_commands"])
    pre = PreCreationApproval(**pre_payload)
    seal_payload = {key: value for key, value in payload["post_creation"].items() if key != "schema"}
    seal_payload["addresses"] = {key: tuple(value) for key, value in seal_payload["addresses"].items()}
    seal_payload["routes"] = {key: tuple(value) for key, value in seal_payload["routes"].items()}
    seal = PostCreationIdentitySeal(**seal_payload)
    return AuthorizationBundle(pre, seal)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorization", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--model-artifact", type=Path, required=True)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--session-id", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--readiness-file", type=Path, required=True)
    parser.add_argument("--duration", type=float, default=30.0,
                        help="bounded capture duration in seconds (1..30)")
    args = parser.parse_args()
    if not 0 < args.duration <= 30:
        parser.error("--duration must be between 1 and 30 seconds")

    bundle = _load_bundle(args.authorization)
    detector = OperationalDetector.load(args.model_artifact)
    store = OperationalEventStore(args.db)
    runtime = OperationalRuntime(OperationalPipeline(detector=detector, store=store))
    runner = StageARunner(
        bundle,
        StageAConfig(
            evidence_dir=args.evidence,
            session_id=args.session_id,
            readiness_path=args.readiness_file,
            max_duration_seconds=args.duration,
        ),
        runtime=runtime,
        current_commit=args.commit,
    )
    evidence = runner.run()
    print(json.dumps({"evidence": str(evidence), "runtime": runtime.readiness()}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
