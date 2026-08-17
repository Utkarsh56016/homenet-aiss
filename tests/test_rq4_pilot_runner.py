"""Unit and integration tests for RQ4 pilot calibration runner components (Attempt 002)."""

from __future__ import annotations

import multiprocessing as mp
import os
import queue
import sys
import threading
import time
from pathlib import Path
import numpy as np
import pytest

# Ensure repository root is on sys.path
repo_root = Path(__file__).resolve().parents[1]
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from homenet_aiss.demo.artifact_resolver import ArtifactResolver
from homenet_aiss.demo.engine import OfflineDecisionEngine
from scripts.research.run_rq4_pilot import (
    PhaseAwareResourceSampler,
    S4PipelineEvaluator,
    enforce_single_thread_controls,
    run_single_condition_attempt002,
)


def test_thread_environment_controls():
    env = enforce_single_thread_controls()
    assert env["omp_num_threads"] == "1"
    assert env["openblas_num_threads"] == "1"
    assert env["mkl_num_threads"] == "1"
    assert env["torch_threads"] == 1
    assert env["torch_interop_threads"] == 1


def test_s4_pipeline_parity_with_demo_engine():
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)

    pilot_evaluator = S4PipelineEvaluator(artifacts)
    demo_engine = OfflineDecisionEngine(artifacts)

    fixture_path = Path("fixtures/demo/danmini_validation_sample_10.csv")
    import pandas as pd
    df = pd.read_csv(fixture_path)

    for i in range(len(df)):
        row_arr = df.iloc[i].to_numpy(dtype=np.float64)

        pilot_res = pilot_evaluator.evaluate_single_record(row_arr, v=1, d=1)
        demo_res = demo_engine.evaluate(row_arr, v=1, d=1, policy="all")[0]

        assert pytest.approx(pilot_res["s_if"]) == demo_res["detector_results"]["isolation_forest"]["score"]
        assert pilot_res["a_if"] == demo_res["detector_results"]["isolation_forest"]["anomaly_decision"]
        assert pytest.approx(pilot_res["s_ae"]) == demo_res["detector_results"]["autoencoder"]["score"]
        assert pilot_res["a_ae"] == demo_res["detector_results"]["autoencoder"]["anomaly_decision"]
        assert pilot_res["c"] == demo_res["detector_results"]["detector_consensus"]["c"]
        assert pilot_res["r"] == demo_res["context"]["composite_risk_r"]
        assert pilot_res["p0"] == demo_res["policy_decisions"]["P0"]
        assert pilot_res["p1"] == demo_res["policy_decisions"]["P1"]
        assert pilot_res["p2"] == demo_res["policy_decisions"]["P2"]


def test_run_single_condition_attempt002_subsaturation_closures():
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)

    dummy_features = np.zeros((20, 115), dtype=np.float64)

    # Run at low rate (10 rec/s) for 1.0s (sub-saturation)
    res = run_single_condition_attempt002(
        evaluator=evaluator,
        workload_features=dummy_features,
        target_rate=10.0,
        duration_s=1.0,
        queue_capacity=100,
        warmup_n=5,
        drain_safety_timeout_s=5.0,
    )

    assert res["accounting_status"] == "VALID"
    acc = res["accounting"]
    assert acc["submitted"] == acc["accepted"] + acc["dropped"]
    assert acc["dropped"] == 0
    assert acc["total_processed"] == acc["accepted"]
    assert acc["residual_queue_final"] == 0
    assert acc["completed_during_measurement"] >= 8  # Majority finish during window

    # Check metric separation
    rates = res["rates"]
    assert rates["actual_offered_rate"] > 0
    assert rates["measurement_completion_rate"] > 0
    assert rates["measurement_drop_rate"] == 0.0


def test_run_single_condition_attempt002_saturation_and_drain_accounting():
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)

    dummy_features = np.zeros((20, 115), dtype=np.float64)

    # Run at 200 rec/s for 0.5s into bounded queue (capacity 5)
    res = run_single_condition_attempt002(
        evaluator=evaluator,
        workload_features=dummy_features,
        target_rate=200.0,
        duration_s=0.5,
        queue_capacity=5,
        warmup_n=5,
        drain_safety_timeout_s=10.0,
    )

    assert res["accounting_status"] == "VALID"
    acc = res["accounting"]
    assert acc["submitted"] == acc["accepted"] + acc["dropped"]
    assert acc["dropped"] > 0
    assert acc["total_processed"] == acc["accepted"]
    assert acc["residual_queue_final"] == 0

    # Ensure drain completions are NOT in measurement completion rate
    assert acc["completed_during_measurement"] <= acc["total_processed"]
    assert res["rates"]["measurement_completion_rate"] == pytest.approx(
        acc["completed_during_measurement"] / res["measurement_duration_s"]
    )


def test_resource_sampler_phase_tagging():
    sampler = PhaseAwareResourceSampler(interval_s=0.02)
    sampler.start()
    time.sleep(0.05)
    sampler.set_phase("MEASUREMENT")
    time.sleep(0.05)
    sampler.set_phase("DRAIN")
    time.sleep(0.05)
    samples = sampler.stop()

    phases = set(s["phase"] for s in samples)
    assert "WARMUP" in phases
    assert "MEASUREMENT" in phases
    assert "DRAIN" in phases
