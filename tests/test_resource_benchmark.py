"""Test suite for RQ1 detector-level resource profiling, workload generator, and target preflight guards."""

import json
from pathlib import Path
import pytest
import numpy as np

from homenet_aiss.benchmarking.resource_profiler import HostType, JetsonTargetProbe, ResourceProfiler
from homenet_aiss.benchmarking.resource_benchmark_runner import BenchmarkExecutionMode, TrackAResourceBenchmarkRunner
from homenet_aiss.benchmarking.workload_generator import RepresentativeWorkloadGenerator
from homenet_aiss.core.config import ExecutionMode, PartitionRole
from homenet_aiss.core.errors import (
    ArtifactIntegrityError,
    FinalTestAccessBlockedError,
    ProvenanceIntegrityError,
    SplitIntegrityError,
)
from homenet_aiss.data.split_manager import SplitManager


def test_workload_generator_exact_counts_and_disjoint_boundaries():
    generator = RepresentativeWorkloadGenerator()
    assert generator.GOVERNED_TOTAL_VALIDATION_ROWS == 111183
    assert len(generator.GOVERNED_VALIDATION_COUNTS) == 9

    manifest_p = Path("research/workloads/rq1-resource/workload-manifest.json")
    assert manifest_p.is_file()

    with open(manifest_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["total_validation_rows"] == 111183
    assert data["final_test_rows_accessed"] == 0
    assert len(data["device_fixtures"]) == 9

    for dev, exp_count in generator.GOVERNED_VALIDATION_COUNTS.items():
        dev_info = data["device_fixtures"][dev]
        assert dev_info["row_count"] == exp_count
        assert dev_info["feature_count"] == 115
        assert dev_info["validation_end_idx"] > dev_info["validation_start_idx"]
        assert dev_info["validation_end_idx"] - dev_info["validation_start_idx"] == exp_count


def test_resource_profiler_telemetry_and_monotonic_timing():
    profiler = ResourceProfiler(device="cpu")
    telemetry = profiler.get_current_memory_telemetry()
    assert "rss_mb" in telemetry
    assert "system_ram_used_mb" in telemetry
    assert "swap_used_mb" in telemetry

    # Verify monotonic performance counter operates reliably
    import time
    t0 = time.perf_counter_ns()
    time.sleep(0.005)
    t1 = time.perf_counter_ns()
    assert t1 > t0
    assert (t1 - t0) >= 4_000_000  # at least 4 ms


def test_jetson_target_probe_on_development_host():
    probe = JetsonTargetProbe.probe_host()
    assert "platform" in probe
    assert "python_version" in probe
    assert "torch_version" in probe
    assert "sklearn_version" in probe
    assert "numpy_version" in probe
    assert "joblib_version" in probe
    assert probe["host_type"] in (HostType.DEVELOPMENT_HOST.value, HostType.UNKNOWN_HOST.value)


def test_runner_permits_smoke_mode_on_development_host():
    runner = TrackAResourceBenchmarkRunner(mode=BenchmarkExecutionMode.DEVELOPMENT_SMOKE)
    guards = runner.verify_preflight_guards()
    assert guards["preflight_passed"] is True
    assert guards["execution_mode"] == BenchmarkExecutionMode.DEVELOPMENT_SMOKE.value


def test_runner_blocks_formal_jetson_mode_on_development_host():
    runner = TrackAResourceBenchmarkRunner(mode=BenchmarkExecutionMode.FORMAL_JETSON_RESOURCE)
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "requires JETSON_TARGET host" in str(exc_info.value)


def test_development_smoke_benchmark_execution():
    runner = TrackAResourceBenchmarkRunner(mode=BenchmarkExecutionMode.DEVELOPMENT_SMOKE)
    res = runner.run_development_smoke_benchmark(
        device_name="Danmini_Doorbell",
        num_warmup=2,
        num_measured=5,
        replicates=1,
        batch_sizes=[1],
    )

    assert res["status"] == "COMPLETED"
    assert res["classification"] == "DEVELOPMENT_ONLY_NON_PUBLICATION_NON_JETSON"
    assert res["final_test_rows_accessed"] == 0
    assert res["total_observations"] == 5

    stats = res["summary_statistics"]
    assert "PREPROCESS" in stats
    assert "IF" in stats
    assert "AE" in stats
    assert "OR" in stats
    assert "AND" in stats
    assert "PIPELINE_FULL" in stats
    assert stats["PIPELINE_FULL"]["p50_us"] > 0.0
