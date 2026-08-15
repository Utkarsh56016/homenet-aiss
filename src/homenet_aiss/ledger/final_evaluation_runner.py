"""Phase 1C: Formal Track A Final Evaluation Runner (Consumes Frozen Artifacts Only)."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
import torch

from homenet_aiss.core.config import ExecutionMode, ExperimentConfig, PartitionRole
from homenet_aiss.core.errors import (
    ArtifactIntegrityError,
    FinalTestAccessBlockedError,
    ProvenanceIntegrityError,
)
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.data.split_manager import SplitManager
from homenet_aiss.evaluation.consensus import DetectorConsensusEvaluator
from homenet_aiss.evaluation.metrics import DetectionMetrics
from homenet_aiss.evaluation.thresholding import ThresholdSelector
from homenet_aiss.ledger.evidence_recorder import EvidenceRecorder
from homenet_aiss.models.autoencoder import PyTorchAutoencoderModule, TrackAAutoencoder
from homenet_aiss.models.isolation_forest import TrackAIsolationForest


class TrackAFinalEvaluationRunner:
    """Orchestrates formal Track A RQ1 evaluation strictly using pre-calibrated frozen artifacts.

    Invariants:
    1. Zero fitting or training calls.
    2. Zero threshold selection or quantile calibration calls.
    3. Zero architecture selection calls.
    4. Mandatory cryptographic verification of all frozen artifact digests prior to evaluation.
    5. Clean Git working tree required for formal evaluation execution.
    """

    def __init__(
        self,
        freeze_manifest_path: Path | str | None = None,
        config: ExperimentConfig | None = None,
        data_dir: Path | str | None = None,
        output_root: Path | str | None = None,
        repo_root: Path | str | None = None,
        device: str | None = None,
    ) -> None:
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[3]).resolve()
        if freeze_manifest_path is None:
            self.freeze_manifest_path = self.repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
        else:
            self.freeze_manifest_path = Path(freeze_manifest_path).resolve()

        self.config = config or ExperimentConfig(execution_mode=ExecutionMode.DEVELOPMENT_VALIDATION)
        self.resolver = DatasetResolver(data_dir=data_dir, repo_root=self.repo_root)
        self.split_manager = SplitManager(resolver=self.resolver, execution_mode=self.config.execution_mode)
        self.recorder = EvidenceRecorder(output_root=output_root, repo_root=self.repo_root)
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")

        self.freeze_manifest = self._load_and_verify_freeze_manifest()

    def _load_and_verify_freeze_manifest(self) -> dict[str, Any]:
        if not self.freeze_manifest_path.is_file():
            raise ArtifactIntegrityError(f"Freeze manifest not found: {self.freeze_manifest_path}")
        with open(self.freeze_manifest_path, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def _compute_sha256(file_path: Path) -> str:
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    def verify_frozen_artifacts(self, base_artifacts_dir: Path | str) -> dict[str, bool]:
        """Validates that all frozen preprocessors, IF models, and AE checkpoints match manifest digests."""
        base_dir = Path(base_artifacts_dir).resolve()
        devices = self.freeze_manifest.get("devices", {})
        verified_count = 0
        total_count = 0

        for dev_name, dev_info in devices.items():
            # 1. Preprocessor
            preproc_rel = dev_info["preprocessor"]["relative_path"]
            preproc_exp_sha = dev_info["preprocessor"]["sha256"]
            preproc_p = base_dir / preproc_rel
            total_count += 1
            if not preproc_p.is_file() or self._compute_sha256(preproc_p) != preproc_exp_sha:
                raise ArtifactIntegrityError(f"Preprocessor checksum mismatch for {dev_name} at {preproc_p}")
            verified_count += 1

            # 2. Isolation Forest
            if_rel = dev_info["isolation_forest_primary"]["relative_path"]
            if_exp_sha = dev_info["isolation_forest_primary"]["sha256"]
            if_p = base_dir / if_rel
            total_count += 1
            if not if_p.is_file() or self._compute_sha256(if_p) != if_exp_sha:
                raise ArtifactIntegrityError(f"Primary IF checksum mismatch for {dev_name} at {if_p}")
            verified_count += 1

            # 3. AE Checkpoints across seeds
            for seed_str, s_info in dev_info["autoencoder"]["retained_seed_models"].items():
                ckpt_rel = s_info["checkpoint_relative_path"]
                ckpt_exp_sha = s_info["checkpoint_sha256"]
                ckpt_p = base_dir / ckpt_rel
                total_count += 1
                if not ckpt_p.is_file() or self._compute_sha256(ckpt_p) != ckpt_exp_sha:
                    raise ArtifactIntegrityError(f"AE checkpoint mismatch for {dev_name} seed {seed_str} at {ckpt_p}")
                verified_count += 1

        return {
            "verified": True,
            "total_artifacts_verified": verified_count,
            "expected_count": total_count,
        }

    def load_frozen_preprocessor(self, device_name: str, base_artifacts_dir: Path | str) -> TrackAPreprocessor:
        """Loads a frozen preprocessor without performing any fitting."""
        dev_info = self.freeze_manifest["devices"][device_name]
        preproc_path = Path(base_artifacts_dir) / dev_info["preprocessor"]["relative_path"]
        exp_sha = dev_info["preprocessor"]["sha256"]
        if self._compute_sha256(preproc_path) != exp_sha:
            raise ArtifactIntegrityError(f"Frozen preprocessor checksum mismatch for {device_name}")
        return TrackAPreprocessor.load(preproc_path)

    def load_frozen_isolation_forest(self, device_name: str, base_artifacts_dir: Path | str) -> TrackAIsolationForest:
        """Loads a frozen Isolation Forest model without performing any fitting."""
        import joblib
        dev_info = self.freeze_manifest["devices"][device_name]
        if_path = Path(base_artifacts_dir) / dev_info["isolation_forest_primary"]["relative_path"]
        exp_sha = dev_info["isolation_forest_primary"]["sha256"]
        if self._compute_sha256(if_path) != exp_sha:
            raise ArtifactIntegrityError(f"Frozen IF model checksum mismatch for {device_name}")
        return joblib.load(if_path)

    def load_frozen_autoencoder(
        self,
        device_name: str,
        seed: int,
        base_artifacts_dir: Path | str,
    ) -> TrackAAutoencoder:
        """Loads a frozen Autoencoder checkpoint for the selected architecture and seed without training."""
        dev_info = self.freeze_manifest["devices"][device_name]
        sel_arch = dev_info["autoencoder"]["selected_architecture"]
        seed_info = dev_info["autoencoder"]["retained_seed_models"][str(seed)]

        ckpt_path = Path(base_artifacts_dir) / seed_info["checkpoint_relative_path"]
        exp_sha = seed_info["checkpoint_sha256"]
        if self._compute_sha256(ckpt_path) != exp_sha:
            raise ArtifactIntegrityError(f"Frozen AE checkpoint checksum mismatch for {device_name} seed {seed}")

        ae_model = TrackAAutoencoder(
            architecture_id=sel_arch,
            seed=seed,
            device=self.device,
        )
        layers = ae_model.CANDIDATE_ARCHITECTURES[sel_arch]
        module = PyTorchAutoencoderModule(layers).to(self.device)
        module.load_state_dict(torch.load(ckpt_path, map_location=self.device, weights_only=True))
        module.eval()
        ae_model.module = module
        ae_model.is_fitted = True
        return ae_model

    @staticmethod
    def compute_five_seed_rq1_macro_f1(
        per_seed_device_f1s: dict[int, dict[str, float]],
    ) -> dict[str, Any]:
        """Computes per-seed 9-device Macro-F1 and summarizes across 5 seeds using mean and sample standard deviation.

        Best-seed selection or reporting is structurally prohibited.
        """
        seeds = sorted(per_seed_device_f1s.keys())
        if len(seeds) != 5:
            raise ValueError(f"Expected exactly 5 reporting seeds, got {len(seeds)}")

        per_seed_macro_f1 = {}
        for s in seeds:
            dev_f1s = list(per_seed_device_f1s[s].values())
            if len(dev_f1s) != 9:
                raise ValueError(f"Expected 9 devices for seed {s}, got {len(dev_f1s)}")
            per_seed_macro_f1[s] = float(np.mean(dev_f1s))

        macro_values = list(per_seed_macro_f1.values())
        mean_macro_f1 = float(np.mean(macro_values))
        std_macro_f1 = float(np.std(macro_values, ddof=1))  # Sample standard deviation

        return {
            "per_seed_macro_f1": per_seed_macro_f1,
            "mean_macro_f1": mean_macro_f1,
            "std_macro_f1": std_macro_f1,
            "best_seed_reporting_prohibited": True,
        }
