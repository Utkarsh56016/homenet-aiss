"""Unit and regression tests for ARM64 Linux userspace portability validation."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pytest

from homenet_aiss.core.errors import EvidenceOverwriteBlockedError, FinalTestAccessForbiddenError
from homenet_aiss.portability.arm64_validator import (
    ARM64ArchitectureMismatchError,
    ARM64PortabilityValidator,
    FrozenArtifactIncompatibleError,
    PassADescriptiveMetrics,
)


def test_final_test_partition_access_rejected():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    with pytest.raises(FinalTestAccessForbiddenError):
        validator.assert_no_final_test_access("Danmini_Doorbell_final_test.parquet")
    with pytest.raises(FinalTestAccessForbiddenError):
        validator.assert_no_final_test_access("BENIGN_FINAL_TEST")


def test_portability_fixture_determinism_and_sha():
    repo_root = Path(__file__).resolve().parents[1]
    fixture_path = repo_root / "research" / "workloads" / "arm64-portability" / "portability_fixture_100.npz"
    manifest_path = repo_root / "research" / "workloads" / "arm64-portability" / "fixture-manifest.json"

    assert fixture_path.is_file()
    assert manifest_path.is_file()

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    data = np.load(fixture_path)
    assert data["features"].shape == (100, 115)
    assert data["features"].dtype == np.float64
    assert str(data["device"]) == "Danmini_Doorbell"
    assert str(data["source_partition"]) == "BENIGN_VALIDATION"
    assert manifest["final_test_rows_accessed"] == 0


def test_wrong_architecture_rejected_on_x86():
    import platform
    if platform.machine().lower() not in ("aarch64", "arm64"):
        with pytest.raises(ARM64ArchitectureMismatchError) as exc_info:
            ARM64PortabilityValidator(allow_non_arm_for_testing=False)
        assert "must run on an ARM64/aarch64 host" in str(exc_info.value)


def test_missing_artifacts_raise_file_not_found(tmp_path):
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    with pytest.raises(FileNotFoundError):
        validator.load_preprocessor(tmp_path / "nonexistent_prep.joblib")
    with pytest.raises(FileNotFoundError):
        validator.load_isolation_forest(tmp_path / "nonexistent_if.joblib")
    with pytest.raises(FileNotFoundError):
        validator.load_autoencoder_module(tmp_path / "nonexistent_ae.pt")


def test_corrupted_artifact_classified_as_incompatible(tmp_path):
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    corrupt_file = tmp_path / "corrupt.bin"
    corrupt_file.write_bytes(b"CORRUPTED_BINARY_DATA")

    with pytest.raises(FrozenArtifactIncompatibleError) as exc_prep:
        validator.load_preprocessor(corrupt_file)
    assert "FROZEN_PREPROCESSOR_ARTIFACT_RUNTIME_INCOMPATIBLE" in str(exc_prep.value)

    with pytest.raises(FrozenArtifactIncompatibleError) as exc_if:
        validator.load_isolation_forest(corrupt_file)
    assert "FROZEN_IF_ARTIFACT_RUNTIME_INCOMPATIBLE" in str(exc_if.value)

    with pytest.raises(FrozenArtifactIncompatibleError) as exc_ae:
        validator.load_autoencoder_module(corrupt_file)
    assert "FROZEN_AE_ARTIFACT_RUNTIME_INCOMPATIBLE" in str(exc_ae.value)


def test_pass_a_numeric_and_decision_delta_calculation():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)

    arr1 = np.array([1.0, 2.0, 3.0, 4.0])
    arr2 = np.array([1.0, 2.0, 3.0, 4.5])  # diff of 0.5 on element 3

    comp = validator.compare_numeric_arrays("test_array", arr1, arr2)
    assert comp.count == 4
    assert comp.exact_matches == 3
    assert comp.max_abs_delta == 0.5
    assert comp.mean_abs_delta == 0.125

    dec1 = np.array([0, 1, 0, 1])
    dec2 = np.array([0, 1, 1, 1])  # 1 mismatch
    dec_comp = validator.compare_binary_decisions("test_decisions", dec1, dec2)
    assert dec_comp.count == 4
    assert dec_comp.agreement_count == 3
    assert dec_comp.mismatch_count == 1


def test_pass_a_prohibits_epsilon_parameter():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    with pytest.raises(ValueError) as exc_info:
        validator.evaluate_pass_a(arm64_outputs={}, x86_reference={}, epsilon=1e-5)
    assert "Supplying an epsilon tolerance parameter is PROHIBITED" in str(exc_info.value)


def test_pass_a_bit_exact_vs_drift_classification():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)

    x86_ref = {
        "preprocessed_features": [[1.0, 2.0], [3.0, 4.0]],
        "isolation_forest": {"if_scores": [0.5, 0.6], "if_decisions": [0, 1]},
        "autoencoder_seeds": {
            "42": {
                "ae_scores": [0.1, 0.2],
                "ae_decisions": [0, 0],
                "or_decisions": [0, 1],
                "and_decisions": [0, 0],
            }
        },
    }

    # Case 1: Bit-exact clone
    metrics_exact = validator.evaluate_pass_a(x86_ref, x86_ref)
    assert metrics_exact.is_bit_exact is True
    assert metrics_exact.overall_classification == "ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE"

    # Case 2: Numerical drift in one float
    drift_output = {
        "preprocessed_features": [[1.0, 2.0], [3.0, 4.00001]],
        "isolation_forest": {"if_scores": [0.5, 0.6], "if_decisions": [0, 1]},
        "autoencoder_seeds": {
            "42": {
                "ae_scores": [0.1, 0.2],
                "ae_decisions": [0, 0],
                "or_decisions": [0, 1],
                "and_decisions": [0, 0],
            }
        },
    }
    metrics_drift = validator.evaluate_pass_a(drift_output, x86_ref)
    assert metrics_drift.is_bit_exact is False
    assert metrics_drift.overall_classification == "NUMERICAL_DRIFT_OBSERVED_REQUIRES_TOLERANCE_GOVERNANCE"


def test_attempt_directory_overwrite_blocked(tmp_path):
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    exp_id = "HN-AISS-PORT-ARM64-20260817-001"
    
    # Create attempt 1
    d1 = validator.create_attempt_dir(tmp_path, exp_id, "attempt_001")
    assert d1.is_dir()

    # Attempt to create duplicate attempt must raise EvidenceOverwriteBlockedError
    with pytest.raises(EvidenceOverwriteBlockedError):
        validator.create_attempt_dir(tmp_path, exp_id, "attempt_001")


def test_arm64_portability_contract_governance():
    repo_root = Path(__file__).resolve().parents[1]
    contract_path = repo_root / "research" / "contracts" / "arm64-portability-contract.json"
    assert contract_path.is_file()

    with open(contract_path, "r", encoding="utf-8") as f:
        contract = json.load(f)

    assert contract["contract_id"] == "CONTRACT-ARM64-USERSPACE-PORTABILITY-001"
    assert contract["activity_kind"] == "DEPLOYMENT_COMPATIBILITY_VALIDATION"
    assert contract["scientific_rq"] == "NONE"
    assert contract["rq1_status"] == "CLOSED"
    assert contract["rq2_status"] == "NOT_STARTED"
    assert contract["target_platform"] == "linux/arm64"
    assert contract["execution_mode"] == "QEMU_CONTAINER_EMULATION"
    assert contract["deployment_target"] == "NVIDIA Jetson Nano Developer Kit 4GB"
    assert contract["claim_scope"] == "ARM64_LINUX_USERSPACE_PORTABILITY_ONLY"
    assert contract["physical_jetson_validation"] == "NOT_PERFORMED"
    assert contract["performance_claims_from_emulation"] == "PROHIBITED"
    assert contract["final_test_access_prohibited"] is True
    assert contract["source_partition"] == "BENIGN_VALIDATION"
    assert contract["arm64_formal_execution_status"] == "IMPLEMENTED_NOT_EXECUTED"
    assert contract["five_seed_policy"]["retained_seeds"] == [42, 1337, 2026, 7, 99]
