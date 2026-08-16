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
    WorkloadIntegrityError,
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

    assert data["workload_id"] == "WORKLOAD-RQ1-BENIGN-VAL-111183-V1"
    assert data["generator_version"] == "1.0.0"
    assert data["dataset_id"] == "DS-NBAIOT-UCI-2018"
    assert data["total_validation_rows"] == 111183
    assert data["final_test_rows_accessed"] == 0
    assert len(data["device_fixtures"]) == 9

    for dev, exp_count in generator.GOVERNED_VALIDATION_COUNTS.items():
        dev_info = data["device_fixtures"][dev]
        assert dev_info["validation_row_count"] == exp_count
        assert dev_info["feature_count"] == 115
        assert len(dev_info["raw_semantic_sha256"]) == 64
        assert len(dev_info["preprocessed_semantic_sha256"]) == 64
        assert dev_info["validation_range"][1] - dev_info["validation_range"][0] == exp_count


def test_workload_generator_validate_workload_method():
    generator = RepresentativeWorkloadGenerator()
    res = generator.validate_workload()
    assert res["verified"] is True
    assert res["total_fixtures_verified"] == 18
    assert res["total_validation_rows_verified"] == 111183
    assert res["final_test_rows_accessed"] == 0


def test_workload_generator_detects_tampering(tmp_path):
    generator = RepresentativeWorkloadGenerator(output_dir=tmp_path)
    with pytest.raises(WorkloadIntegrityError):
        generator.validate_workload()


def test_host_classification_matrix():
    # 1. Jetson Nano Developer Kit -> Accepted
    c1 = JetsonTargetProbe.classify_host(
        model_str="NVIDIA Jetson Nano Developer Kit",
        is_tegra=True,
        machine="aarch64",
    )
    assert c1 == HostType.JETSON_NANO_TARGET

    # 2. Jetson AGX Orin -> OTHER_JETSON (rejected for Nano formal mode)
    c2 = JetsonTargetProbe.classify_host(
        model_str="NVIDIA Jetson AGX Orin Developer Kit",
        is_tegra=True,
        machine="aarch64",
    )
    assert c2 == HostType.OTHER_JETSON

    # 3. Jetson Xavier NX -> OTHER_JETSON (rejected for Nano formal mode)
    c3 = JetsonTargetProbe.classify_host(
        model_str="NVIDIA Jetson Xavier NX Developer Kit",
        is_tegra=True,
        machine="aarch64",
    )
    assert c3 == HostType.OTHER_JETSON

    # 4. x86_64 development host -> DEVELOPMENT_HOST
    c4 = JetsonTargetProbe.classify_host(
        model_str=None,
        is_tegra=False,
        machine="x86_64",
    )
    assert c4 == HostType.DEVELOPMENT_HOST

    # 5. Generic unknown ARM -> UNKNOWN_HOST
    c5 = JetsonTargetProbe.classify_host(
        model_str="Generic ARM Board",
        is_tegra=False,
        machine="aarch64",
    )
    assert c5 == HostType.UNKNOWN_HOST


def test_tegrastats_line_parser():
    sample_line = (
        "RAM 1422/3964MB (lfb 215x4MB) SWAP 0/1982MB (cached 0MB) CPU [25%@1479,15%@1479,10%@1479,8%@1479] "
        "EMC_FREQ 10%@1600 GR3D_FREQ 45%@921 AO@42C GPU@43.5C PMIC@100C AUX@41.5C CPU@44C thermal@43.2C POM_5V_IN 3150/3150"
    )
    parsed = ResourceProfiler.parse_tegrastats_line(sample_line)
    assert parsed["ram_used_mb"] == 1422.0
    assert parsed["ram_total_mb"] == 3964.0
    assert parsed["gr3d_percent"] == 45.0
    assert parsed["emc_percent"] == 10.0
    assert parsed["temperatures_c"]["GPU"] == 43.5
    assert parsed["temperatures_c"]["CPU"] == 44.0


def test_resource_profiler_telemetry_and_monotonic_timing():
    profiler = ResourceProfiler(device="cpu")
    telemetry = profiler.get_current_memory_telemetry()
    assert "rss_mb" in telemetry
    assert "system_ram_used_mb" in telemetry
    assert "swap_used_mb" in telemetry
    assert "process_cpu_percent" in telemetry
    assert "system_cpu_percent" in telemetry

    # Verify monotonic timing
    import time
    t0 = time.perf_counter_ns()
    time.sleep(0.005)
    t1 = time.perf_counter_ns()
    assert t1 > t0
    assert (t1 - t0) >= 4_000_000


def test_runner_permits_smoke_mode_on_development_host():
    runner = TrackAResourceBenchmarkRunner(mode=BenchmarkExecutionMode.DEVELOPMENT_SMOKE)
    guards = runner.verify_preflight_guards()
    assert guards["preflight_passed"] is True
    assert guards["execution_mode"] == BenchmarkExecutionMode.DEVELOPMENT_SMOKE.value


def test_runner_blocks_formal_jetson_mode_on_development_host():
    runner = TrackAResourceBenchmarkRunner(mode=BenchmarkExecutionMode.FORMAL_JETSON_RESOURCE)
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "requires JETSON_NANO_TARGET host" in str(exc_info.value)


def test_runner_workload_validation_mode():
    runner = TrackAResourceBenchmarkRunner(mode=BenchmarkExecutionMode.WORKLOAD_VALIDATION)
    res = runner.execute_workload_validation_mode()
    assert res["status"] == "COMPLETED"
    assert res["total_fixtures_verified"] == 18
    assert res["total_validation_rows_verified"] == 111183
    assert res["final_test_rows_accessed"] == 0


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
