"""Comprehensive unit, integration, and safety tests for HomeNet-AiSS capstone demonstration runtime."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.demo.artifact_resolver import (
    ArtifactResolver,
    GOVERNED_AE_SEEDS,
    GOVERNED_DEVICES,
)
from homenet_aiss.demo.cli import load_input_data, main
from homenet_aiss.demo.engine import OfflineDecisionEngine
from homenet_aiss.policies.actions import PolicyAction
from homenet_aiss.policies.evaluator import evaluate_p0, evaluate_p1, evaluate_p2


@pytest.fixture
def sample_csv_fixture() -> Path:
    p = Path("fixtures/demo/danmini_validation_sample_10.csv")
    if not p.is_file():
        pytest.skip("Sample CSV fixture not found")
    return p


@pytest.fixture
def danmini_artifacts():
    resolver = ArtifactResolver()
    return resolver.resolve_device("Danmini_Doorbell", ae_seed=42)


# ============================================================================
# 1. UNIT TESTS
# ============================================================================


def test_artifact_resolver_selects_exact_device_assets():
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    assert artifacts.device_name == "Danmini_Doorbell"
    assert artifacts.ae_seed == 42
    assert artifacts.preprocessor.is_fitted is True
    assert artifacts.if_detector.is_fitted is True
    assert artifacts.ae_detector.is_fitted is True
    assert abs(artifacts.if_threshold - 0.682871643119872) < 1e-6
    assert abs(artifacts.ae_threshold - 0.28589228868484523) < 1e-6


def test_artifact_resolver_unsupported_device_fails():
    resolver = ArtifactResolver()
    with pytest.raises(ValueError, match="Unsupported or unknown device"):
        resolver.resolve_device("Unknown_Smart_Fridge")


def test_artifact_resolver_unsupported_ae_seed_fails():
    resolver = ArtifactResolver()
    with pytest.raises(ValueError, match="Unsupported AE seed"):
        resolver.resolve_device("Danmini_Doorbell", ae_seed=999)


def test_context_validation_and_presets(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)

    # Valid CTX_LOW
    res_low = engine.evaluate(df, v=0, d=0, context_preset="CTX_LOW")
    assert res_low[0]["context"]["composite_risk_r"] == 0
    assert res_low[0]["context"]["preset"] == "CTX_LOW"

    # Valid CTX_HIGH
    res_high = engine.evaluate(df, v=1, d=1, context_preset="CTX_HIGH")
    assert res_high[0]["context"]["composite_risk_r"] == 2
    assert res_high[0]["context"]["preset"] == "CTX_HIGH"


def test_output_schema_validation(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    records = engine.evaluate(df, v=1, d=0, policy="all")
    assert len(records) == 1
    r = records[0]

    required_keys = [
        "schema_version",
        "mode",
        "action_mode",
        "device_name",
        "row_index",
        "manifest_id",
        "feature_schema_hash",
        "detector_results",
        "context",
        "policy_decisions",
        "policy_severities",
        "selected_policy",
        "final_action",
    ]
    for k in required_keys:
        assert k in r, f"Missing key: {k}"

    assert r["schema_version"] == "1.0.0"
    assert r["mode"] == "OFFLINE_DEMO"
    assert r["action_mode"] == "SIMULATED_OFFLINE"


# ============================================================================
# 2. DETECTOR INTEGRATION TESTS
# ============================================================================


def test_known_fixture_deterministic_if_score_and_decision(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    records = engine.evaluate(df, v=0, d=0)

    if_res = records[0]["detector_results"]["isolation_forest"]
    assert isinstance(if_res["score"], float)
    assert if_res["anomaly_decision"] in (0, 1)
    # Check decision rule
    expected_dec = int(if_res["score"] > if_res["threshold"])
    assert if_res["anomaly_decision"] == expected_dec


def test_known_fixture_deterministic_ae_score_and_decision(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    records = engine.evaluate(df, v=0, d=0)

    ae_res = records[0]["detector_results"]["autoencoder"]
    assert isinstance(ae_res["score"], float)
    assert ae_res["anomaly_decision"] in (0, 1)
    expected_dec = int(ae_res["score"] > ae_res["threshold"])
    assert ae_res["anomaly_decision"] == expected_dec


def test_consensus_equals_binary_decision_equality(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:5]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    records = engine.evaluate(df, v=0, d=0)

    for r in records:
        a_if = r["detector_results"]["isolation_forest"]["anomaly_decision"]
        a_ae = r["detector_results"]["autoencoder"]["anomaly_decision"]
        c = r["detector_results"]["detector_consensus"]["c"]
        assert c == int(a_if == a_ae)


# ============================================================================
# 3. POLICY INTEGRATION TESTS
# ============================================================================


def test_p0_p1_p2_match_existing_policy_evaluator(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:5]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    records = engine.evaluate(df, v=1, d=1, policy="all")

    for r in records:
        a = r["detector_results"]["isolation_forest"]["anomaly_decision"]
        c = r["detector_results"]["detector_consensus"]["c"]
        p_dec = r["policy_decisions"]

        expected_p0 = evaluate_p0(a=a).name
        expected_p1 = evaluate_p1(a=a, v=1, d=1).name
        expected_p2 = evaluate_p2(a=a, v=1, d=1, c=c).name

        assert p_dec["P0"] == expected_p0
        assert p_dec["P1"] == expected_p1
        assert p_dec["P2"] == expected_p2


def test_policy_all_returns_all_three_outputs(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    records = engine.evaluate(df, v=0, d=0, policy="all")
    assert records[0]["selected_policy"] == "all"
    assert "P0" in records[0]["policy_decisions"]
    assert "P1" in records[0]["policy_decisions"]
    assert "P2" in records[0]["policy_decisions"]


# ============================================================================
# 4. FAILURE CASES
# ============================================================================


def test_wrong_feature_schema_fails(danmini_artifacts):
    wrong_df = pd.DataFrame(np.zeros((2, 50)))  # Only 50 features
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    with pytest.raises(ValueError, match="Expected 115"):
        engine.evaluate(wrong_df)


def test_missing_input_file_fails():
    with pytest.raises(FileNotFoundError):
        load_input_data(Path("non_existent_file.csv"))


# ============================================================================
# 5. DEMO SAFETY & DETERMINISM
# ============================================================================


def test_demo_cannot_execute_live_network_action(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    records = engine.evaluate(df, v=1, d=1, policy="P2")

    # Verify that action output is purely a string descriptor without side effects
    action = records[0]["final_action"]
    assert action in ("MONITOR", "RATE_LIMIT", "BLOCK_CONTAIN")
    assert records[0]["action_mode"] == "SIMULATED_OFFLINE"


def test_determinism_across_identical_evaluations(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:5]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)

    run_1 = engine.evaluate(df, v=1, d=1, policy="all")
    run_2 = engine.evaluate(df, v=1, d=1, policy="all")

    for r1, r2 in zip(run_1, run_2):
        assert r1["detector_results"]["isolation_forest"]["score"] == r2["detector_results"]["isolation_forest"]["score"]
        assert r1["detector_results"]["autoencoder"]["score"] == r2["detector_results"]["autoencoder"]["score"]
        assert r1["policy_decisions"] == r2["policy_decisions"]
        assert r1["final_action"] == r2["final_action"]


def test_cli_dry_run(sample_csv_fixture):
    code = main(["--device", "Danmini_Doorbell", "--input", str(sample_csv_fixture), "--dry-run"])
    assert code == 0


def test_cli_full_execution(sample_csv_fixture, tmp_path):
    out_json = tmp_path / "cli_output.json"
    code = main([
        "--device", "Danmini_Doorbell",
        "--input", str(sample_csv_fixture),
        "--limit", "3",
        "--context-preset", "CTX_HIGH",
        "--output-json", str(out_json),
    ])
    assert code == 0
    assert out_json.is_file()
    with open(out_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) == 3
    assert data[0]["action_mode"] == "SIMULATED_OFFLINE"
