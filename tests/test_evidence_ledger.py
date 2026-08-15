"""Test evidence ledger unique attempt generation, fail-on-overwrite, failure preservation, and checksums."""

import json
from pathlib import Path
import pytest
from homenet_aiss.core.config import ExperimentConfig
from homenet_aiss.core.errors import EvidenceOverwriteBlockedError
from homenet_aiss.ledger.evidence_recorder import EvidenceRecorder


def test_evidence_recorder_lifecycle(tmp_path):
    recorder = EvidenceRecorder(output_root=tmp_path)
    config = ExperimentConfig.from_governed_contracts()

    exp_id = recorder.generate_experiment_id(date_str="20260815", sequence_num=1)
    assert exp_id == "HN-AISS-P1A-20260815-001"

    # Create attempt 1
    attempt_info = recorder.create_attempt(
        experiment_id=exp_id,
        attempt_num=1,
        config=config,
    )

    attempt_dir = attempt_info["attempt_dir"]
    raw_dir = attempt_info["raw_dir"]
    manifest_path = attempt_info["manifest_path"]

    assert attempt_dir.is_dir()
    assert raw_dir.is_dir()
    assert manifest_path.is_file()

    # Write a test raw artifact
    dummy_raw_file = raw_dir / "test_artifact.bin"
    with open(dummy_raw_file, "wb") as f:
        f.write(b"SAMPLE_RAW_BINARY_DATA")

    # Complete attempt
    recorder.record_attempt_completion(
        attempt_dir=attempt_dir,
        status="COMPLETED",
        derived_metrics={"f1": 0.95},
    )

    with open(manifest_path, "r", encoding="utf-8") as f:
        saved_manifest = json.load(f)

    assert saved_manifest["status"] == "COMPLETED"
    assert "raw_checksums" in saved_manifest
    assert "raw/test_artifact.bin" in saved_manifest["raw_checksums"]


def test_evidence_recorder_fail_on_collision(tmp_path):
    recorder = EvidenceRecorder(output_root=tmp_path)
    exp_id = "HN-AISS-P1A-20260815-001"

    recorder.create_attempt(experiment_id=exp_id, attempt_num=1)

    # Attempt to create duplicate attempt must raise EvidenceOverwriteBlockedError
    with pytest.raises(EvidenceOverwriteBlockedError) as exc_info:
        recorder.create_attempt(experiment_id=exp_id, attempt_num=1)
    assert "Attempt directory already exists" in str(exc_info.value)
