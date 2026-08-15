"""Test Phase 1C Track A Freeze Manifest, Final Runner Invariants, and Provenance Hardening."""

from pathlib import Path
import numpy as np
import pytest

from homenet_aiss.core.config import ExecutionMode, ExperimentConfig, PartitionRole
from homenet_aiss.core.errors import (
    ArtifactIntegrityError,
    FinalTestAccessBlockedError,
    ProvenanceIntegrityError,
)
from homenet_aiss.ledger.evidence_recorder import EvidenceRecorder
from homenet_aiss.ledger.final_evaluation_runner import TrackAFinalEvaluationRunner


def test_freeze_manifest_loads_and_verifies_all_phase1b_artifacts():
    freeze_path = Path("research/contracts/track-a-freeze-manifest.json")
    assert freeze_path.is_file()

    runner = TrackAFinalEvaluationRunner(freeze_manifest_path=freeze_path)
    base_artifacts_dir = Path("experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001")

    res = runner.verify_frozen_artifacts(base_artifacts_dir)
    assert res["verified"] is True
    # 9 preprocessors + 9 primary IF + (9 devices * 5 seeds = 45 AE checkpoints) = 63
    assert res["total_artifacts_verified"] == 63


def test_freeze_manifest_tampering_fails_closed(tmp_path):
    freeze_path = Path("research/contracts/track-a-freeze-manifest.json")
    runner = TrackAFinalEvaluationRunner(freeze_manifest_path=freeze_path)

    # Empty directory simulates missing / tampered artifacts
    with pytest.raises(ArtifactIntegrityError) as exc_info:
        runner.verify_frozen_artifacts(tmp_path)
    assert "checksum mismatch" in str(exc_info.value)


def test_dirty_working_tree_blocks_formal_evaluation_mode(tmp_path, monkeypatch):
    # Mock provenance tracker to simulate a dirty working tree
    recorder = EvidenceRecorder(output_root=tmp_path)
    monkeypatch.setattr(
        recorder.provenance_tracker,
        "capture_provenance",
        lambda: {"git_commit": "0084de0", "git_working_tree_clean": False},
    )

    formal_config = ExperimentConfig(execution_mode=ExecutionMode.FINAL_EVALUATION)
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        recorder.create_attempt("HN-AISS-FORMAL-001", 1, formal_config)
    assert "requires a clean Git working tree" in str(exc_info.value)


def test_five_seed_rq1_macro_f1_aggregation():
    # Synthetic per-seed per-device F1 scores across 9 devices and 5 seeds
    rng = np.random.RandomState(42)
    devices = [f"dev_{i}" for i in range(9)]
    seeds = [42, 1337, 2026, 7, 99]

    per_seed_f1s = {}
    for s in seeds:
        per_seed_f1s[s] = {d: float(0.85 + rng.uniform(-0.05, 0.05)) for d in devices}

    summary = TrackAFinalEvaluationRunner.compute_five_seed_rq1_macro_f1(per_seed_f1s)
    assert len(summary["per_seed_macro_f1"]) == 5
    assert 0.80 <= summary["mean_macro_f1"] <= 0.90
    assert summary["std_macro_f1"] >= 0.0
    assert summary["best_seed_reporting_prohibited"] is True


def test_final_runner_blocks_final_test_access_in_dev_mode():
    runner = TrackAFinalEvaluationRunner()
    assert runner.config.execution_mode == ExecutionMode.DEVELOPMENT_VALIDATION

    with pytest.raises(FinalTestAccessBlockedError):
        runner.split_manager.load_benign_partition("Danmini_Doorbell", PartitionRole.BENIGN_FINAL_TEST)

    with pytest.raises(FinalTestAccessBlockedError):
        runner.split_manager.load_attack_partition("Danmini_Doorbell", "Danmini_Doorbell/gafgyt_attacks/combo.csv")
