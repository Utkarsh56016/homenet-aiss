"""Unit and integration tests for RQ4 Primary Systems Evaluation Runner and Execution Engine."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
import numpy as np
import pytest

# Ensure repository root is on sys.path
repo_root = Path(__file__).resolve().parents[1]
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from homenet_aiss.data.split_manager import FROZEN_BENIGN_COUNTS
from homenet_aiss.demo.artifact_resolver import ArtifactResolver
from homenet_aiss.demo.engine import OfflineDecisionEngine
from scripts.research.run_rq4_primary import (
    ContractLoader,
    S4PipelineEvaluator,
    enforce_single_thread_controls,
    generate_balanced_run_schedule,
    run_preflight_verification,
    run_primary_condition,
    verify_execution_inputs,
    execute_primary_benchmark_loop,
)


def test_contract_loading_and_hash_verification():
    contract = ContractLoader.load_and_verify(repo_root)
    assert contract["record_version"] == 3
    assert contract["artifact_status"] == "FROZEN_FOR_PRIMARY_EXECUTION"
    assert len(contract["device_scope"]["devices"]) == 9
    assert len(contract["workload_contract"]["load_points"]) == 8


def test_gate_authorization_fail_closed():
    res = subprocess.run(
        [sys.executable, "scripts/research/run_rq4_primary.py", "--execute", "--experiment-id", "HN-AISS-R4-20260818-001"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    assert res.returncode != 0
    assert "PRIMARY_EXECUTION_NOT_AUTHORIZED" in res.stderr


def test_9_devices_enumeration_and_workload_counts():
    contract = ContractLoader.load_and_verify(repo_root)
    devices = contract["device_scope"]["devices"]
    assert len(devices) == 9

    workload_dir = repo_root / "research/workloads/rq1-resource"
    for dev in devices:
        raw_path = workload_dir / f"workload_raw_{dev}.npz"
        assert raw_path.exists(), f"Missing workload for {dev}"
        npz = np.load(raw_path)
        feats = npz["features"]
        expected_rows = FROZEN_BENIGN_COUNTS[dev]["validation"]
        assert feats.shape[0] == expected_rows, f"{dev}: row count mismatch"
        assert feats.shape[1] == 115, f"{dev}: feature count mismatch"


def test_s4_decision_parity_across_all_9_devices():
    contract = ContractLoader.load_and_verify(repo_root)
    devices = contract["device_scope"]["devices"]
    resolver = ArtifactResolver()

    workload_dir = repo_root / "research/workloads/rq1-resource"

    for dev in devices:
        artifacts = resolver.resolve_device(dev, ae_seed=42)
        evaluator = S4PipelineEvaluator(artifacts)
        demo_engine = OfflineDecisionEngine(artifacts)

        raw_path = workload_dir / f"workload_raw_{dev}.npz"
        npz = np.load(raw_path)
        row = npz["features"][0]

        eval_res = evaluator.evaluate_single_record(row, v=1, d=1)
        demo_res = demo_engine.evaluate(row, v=1, d=1, policy="all")[0]

        assert eval_res["a_if"] == demo_res["detector_results"]["isolation_forest"]["anomaly_decision"]
        assert eval_res["a_ae"] == demo_res["detector_results"]["autoencoder"]["anomaly_decision"]
        assert eval_res["c"] == demo_res["detector_results"]["detector_consensus"]["c"]
        assert eval_res["r"] == demo_res["context"]["composite_risk_r"]
        assert eval_res["r"] == 2
        assert eval_res["p0"] == demo_res["policy_decisions"]["P0"]
        assert eval_res["p1"] == demo_res["policy_decisions"]["P1"]
        assert eval_res["p2"] == demo_res["policy_decisions"]["P2"]


def test_schedule_generation_exact_count_and_uniqueness():
    contract = ContractLoader.load_and_verify(repo_root)
    devices = contract["device_scope"]["devices"]
    load_points = contract["workload_contract"]["load_points"]

    schedule = generate_balanced_run_schedule(devices, load_points, repetitions=5)
    assert len(schedule) == 360

    cond_ids = [c["condition_id"] for c in schedule]
    assert len(set(cond_ids)) == 360, "Condition IDs must be strictly unique"

    # Verify distribution per device
    dev_counts = {}
    for c in schedule:
        dev_counts[c["device"]] = dev_counts.get(c["device"], 0) + 1
    for dev in devices:
        assert dev_counts[dev] == 40  # 8 loads * 5 reps = 40


def test_thread_environment_controls():
    env = enforce_single_thread_controls()
    assert env["omp_num_threads"] == "1"
    assert env["openblas_num_threads"] == "1"
    assert env["mkl_num_threads"] == "1"
    assert env["torch_threads"] == 1
    assert env["torch_interop_threads"] == 1


def test_primary_condition_execution_mechanics_synthetic():
    """Tests run_primary_condition using a tiny duration and synthetic input array."""
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)

    synthetic_workload = np.random.randn(20, 115).astype(np.float32)

    cond_result = run_primary_condition(
        condition_id="test_cond_synthetic_001",
        device="Danmini_Doorbell",
        load_id="L_TEST",
        target_rate=50.0,
        repetition=1,
        workload_features=synthetic_workload,
        artifacts=artifacts,
        duration_s=0.1,
        warmup_decisions=5,
        queue_capacity=50,
        v=1,
        d=1,
    )

    assert cond_result["status"] == "VALID"
    assert cond_result["submitted"] > 0
    assert cond_result["processed_total"] == cond_result["accepted"]
    assert cond_result["submitted"] == cond_result["accepted"] + cond_result["dropped"]
    assert cond_result["accounting_validation"]["disjoint_closure"] is True
    assert cond_result["accounting_validation"]["union_closure"] is True
    assert cond_result["accounting_validation"]["processed_closure"] is True
    assert cond_result["accounting_validation"]["exact_count_match"] is True
    assert cond_result["accounting_validation"]["producer_exit_ok"] is True
    assert len(cond_result["raw_timings"]) == cond_result["accepted"]
    assert len(cond_result["resource_samples"]) > 0


def test_preflight_verification_report_generation():
    rep = run_preflight_verification(repo_root, preflight_version="test_preflight")
    assert rep["preflight_status"] == "PASS_READY_FOR_EXECUTION_AUTHORIZATION"
    assert rep["governed_devices_verified_count"] == 9
    assert rep["total_scheduled_conditions"] == 360
    assert rep["primary_execution_authorized"] is False
    assert rep["runner_execution_engine_present"] is True

    # Verify non-null AE seed 42 hashes
    for dev, art in rep["artifact_manifest"].items():
        assert art["governed_ae_model_sha256"] is not None
        assert len(art["governed_ae_model_sha256"]) == 64

    preflight_dir = repo_root / "research/preflight/rq4-primary/test_preflight"
    assert (preflight_dir / "preflight-report.json").exists()
    assert (preflight_dir / "device_workload_manifest.json").exists()
    assert (preflight_dir / "device_artifact_manifest.json").exists()
    assert (preflight_dir / "run_schedule_360.json").exists()
    assert (preflight_dir / "environment_manifest.json").exists()
    assert (preflight_dir / "sha256_manifest.json").exists()

    # Clean up test directory
    import shutil
    shutil.rmtree(preflight_dir, ignore_errors=True)


def test_verify_execution_inputs_pass():
    res = verify_execution_inputs(repo_root, preflight_version="preflight_002", check_git=False)
    assert res["status"] == "PASS_EXECUTION_INPUTS_LOCKED"
    assert res["preflight_version"] == "preflight_002"
    assert len(res["schedule_sha256"]) == 64
    assert len(res["workload_manifest_sha256"]) == 64
    assert len(res["artifact_manifest_sha256"]) == 64


def test_verify_execution_inputs_detects_tampered_manifest():
    sha_manifest_path = repo_root / "research/preflight/rq4-primary/preflight_002/sha256_manifest.json"
    original = sha_manifest_path.read_text(encoding="utf-8")
    try:
        data = json.loads(original)
        data["run_schedule_360.json"] = "0000000000000000000000000000000000000000000000000000000000000000"
        sha_manifest_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

        with pytest.raises(ValueError, match="Preflight SHA mismatch"):
            verify_execution_inputs(repo_root, preflight_version="preflight_002", check_git=False)
    finally:
        sha_manifest_path.write_text(original, encoding="utf-8")
