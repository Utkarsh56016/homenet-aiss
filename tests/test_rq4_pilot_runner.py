"""Unit and integration tests for RQ4 pilot calibration runner components."""

from __future__ import annotations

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
    MonotonicScheduler,
    S4PipelineEvaluator,
    enforce_single_thread_controls,
    run_single_condition,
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

    # 1. Pilot Evaluator
    pilot_evaluator = S4PipelineEvaluator(artifacts)

    # 2. B1 Demo Engine
    demo_engine = OfflineDecisionEngine(artifacts)

    # Load 10 sample fixture rows
    fixture_path = Path("fixtures/demo/danmini_validation_sample_10.csv")
    import pandas as pd
    df = pd.read_csv(fixture_path)

    for i in range(len(df)):
        row_arr = df.iloc[i].to_numpy(dtype=np.float64)

        # S4 Decision via pilot evaluator
        pilot_res = pilot_evaluator.evaluate_single_record(row_arr, v=1, d=1)

        # S4 Decision via demo engine
        demo_res_list = demo_engine.evaluate(row_arr, v=1, d=1, policy="all")
        demo_res = demo_res_list[0]

        # Verify numerical parity
        assert pytest.approx(pilot_res["s_if"]) == demo_res["detector_results"]["isolation_forest"]["score"]
        assert pilot_res["a_if"] == demo_res["detector_results"]["isolation_forest"]["anomaly_decision"]
        assert pytest.approx(pilot_res["s_ae"]) == demo_res["detector_results"]["autoencoder"]["score"]
        assert pilot_res["a_ae"] == demo_res["detector_results"]["autoencoder"]["anomaly_decision"]
        assert pilot_res["c"] == demo_res["detector_results"]["detector_consensus"]["c"]
        assert pilot_res["r"] == demo_res["context"]["composite_risk_r"]
        assert pilot_res["p0"] == demo_res["policy_decisions"]["P0"]
        assert pilot_res["p1"] == demo_res["policy_decisions"]["P1"]
        assert pilot_res["p2"] == demo_res["policy_decisions"]["P2"]


def test_scheduler_accounting_and_drop_new_overflow():
    q = queue.Queue(maxsize=10)
    accounting = {"submitted": 0, "accepted": 0, "dropped": 0}
    stop_event = threading.Event()

    dummy_features = np.ones((50, 115), dtype=np.float64)

    # Run producer at 500 rec/s for 0.05s into small queue
    MonotonicScheduler.run_producer(
        workload_features=dummy_features,
        target_rate=500.0,
        duration_seconds=0.05,
        input_queue=q,
        queue_capacity=5,
        stop_event=stop_event,
        accounting=accounting,
    )

    # Verify accounting closures
    assert accounting["submitted"] == accounting["accepted"] + accounting["dropped"]
    assert accounting["accepted"] <= 5
    assert accounting["dropped"] > 0


def test_run_single_condition_invariants():
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)

    dummy_features = np.zeros((20, 115), dtype=np.float64)

    # Run single condition at 20 rec/s for 0.5s
    res = run_single_condition(
        evaluator=evaluator,
        workload_features=dummy_features,
        target_rate=20.0,
        duration_s=0.5,
        queue_capacity=100,
        warmup_n=5,
    )

    acc = res["accounting"]
    assert acc["submitted"] == acc["accepted"] + acc["dropped"]
    assert acc["processed"] == acc["accepted"]
    assert res["service_time_mean_ms"] >= 0
    assert res["queue_wait_mean_ms"] >= 0
    assert res["total_time_mean_ms"] >= res["service_time_mean_ms"]
