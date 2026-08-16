"""Command-line interface for detector resource profiling, target preflight, and workload validation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from homenet_aiss.benchmarking.resource_benchmark_runner import (
    BenchmarkExecutionMode,
    TrackAResourceBenchmarkRunner,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="HomeNet-AiSS RQ1 Detector Resource Benchmark CLI",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--mode",
        type=str,
        choices=[m.value for m in BenchmarkExecutionMode],
        default=BenchmarkExecutionMode.DEVELOPMENT_SMOKE.value,
        help="Benchmark execution mode",
    )
    parser.add_argument(
        "--preflight-only",
        action="store_true",
        help="Run only preflight verification guards without executing benchmark observations",
    )
    parser.add_argument(
        "--device-name",
        type=str,
        default="Danmini_Doorbell",
        help="Target device fixture name for development smoke",
    )
    parser.add_argument(
        "--base-artifacts-dir",
        type=str,
        default="experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001",
        help="Path to Phase 1B frozen artifacts directory",
    )
    parser.add_argument(
        "--experiment-id",
        type=str,
        default="HN-AISS-R1-RES-20260816-001",
        help="Formal experiment identifier",
    )
    parser.add_argument(
        "--attempt-id",
        type=str,
        default="attempt_001",
        help="Formal attempt identifier",
    )

    args = parser.parse_args()

    mode_enum = BenchmarkExecutionMode(args.mode)
    runner = TrackAResourceBenchmarkRunner(mode=mode_enum)

    if args.preflight_only:
        try:
            audit = runner.verify_preflight_guards(
                base_artifacts_dir=args.base_artifacts_dir,
                experiment_id=args.experiment_id,
                attempt_id=args.attempt_id,
            )
            print(json.dumps(audit, indent=2))
            return 0
        except Exception as e:
            print(f"PREFLIGHT_FAILED: {e}", file=sys.stderr)
            return 1

    if mode_enum == BenchmarkExecutionMode.WORKLOAD_VALIDATION:
        try:
            res = runner.execute_workload_validation_mode()
            print(json.dumps(res, indent=2))
            return 0
        except Exception as e:
            print(f"WORKLOAD_VALIDATION_FAILED: {e}", file=sys.stderr)
            return 1

    if mode_enum == BenchmarkExecutionMode.DEVELOPMENT_SMOKE:
        try:
            res = runner.run_development_smoke_benchmark(
                device_name=args.device_name,
                base_artifacts_dir=args.base_artifacts_dir,
            )
            print(json.dumps(res, indent=2))
            return 0
        except Exception as e:
            print(f"DEVELOPMENT_SMOKE_FAILED: {e}", file=sys.stderr)
            return 1

    if mode_enum == BenchmarkExecutionMode.FORMAL_JETSON_RESOURCE:
        print(
            "ERROR: FORMAL_JETSON_RESOURCE requires explicit human gate authorization and is not automated here.",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
