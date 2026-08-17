"""ARM64 Linux userspace portability validator and Pass A descriptive comparison engine."""

from __future__ import annotations

import hashlib
import json
import os
import platform
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
import torch

from homenet_aiss.core.errors import EvidenceOverwriteBlockedError, FinalTestAccessForbiddenError
from homenet_aiss.models.autoencoder import PyTorchAutoencoderModule


class ARM64ArchitectureMismatchError(RuntimeError):
    """Raised when ARM64 container execution resolves to non-ARM architecture."""


class FrozenArtifactIncompatibleError(RuntimeError):
    """Raised when a frozen serialized artifact cannot be loaded directly in the ARM64 runtime."""


@dataclass(frozen=True)
class NumericArrayComparison:
    name: str
    count: int
    exact_matches: int
    max_abs_delta: float
    mean_abs_delta: float
    p50_abs_delta: float
    p95_abs_delta: float
    p99_abs_delta: float
    max_relative_delta: float


@dataclass(frozen=True)
class BinaryDecisionComparison:
    name: str
    count: int
    agreement_count: int
    mismatch_count: int


@dataclass(frozen=True)
class PassADescriptiveMetrics:
    overall_classification: str
    numeric_comparisons: list[NumericArrayComparison]
    decision_comparisons: list[BinaryDecisionComparison]
    is_bit_exact: bool
    final_test_rows_accessed: int = 0


class ARM64PortabilityValidator:
    """Validates direct execution portability of frozen Track A artifacts on ARM64 userspace."""

    EXPECTED_ARCHITECTURES = ("aarch64", "arm64")

    def __init__(self, repo_root: Path | str | None = None, allow_non_arm_for_testing: bool = False) -> None:
        if repo_root is None:
            self.repo_root = Path(__file__).resolve().parents[3]
        else:
            self.repo_root = Path(repo_root).resolve()

        self.allow_non_arm_for_testing = allow_non_arm_for_testing
        self._check_architecture()

    def _check_architecture(self) -> None:
        current_arch = platform.machine().lower()
        if not self.allow_non_arm_for_testing and current_arch not in self.EXPECTED_ARCHITECTURES:
            raise ARM64ArchitectureMismatchError(
                f"ARM64 portability validator must run on an ARM64/aarch64 host or container. "
                f"Observed platform.machine(): '{current_arch}'. Execution halted."
            )

    @staticmethod
    def assert_no_final_test_access(partition_name: str) -> None:
        """Fails closed if any final-test partition is accessed."""
        if "final_test" in partition_name.lower():
            raise FinalTestAccessForbiddenError(
                f"Access to partition '{partition_name}' is strictly prohibited during portability validation."
            )

    @classmethod
    def load_preprocessor(cls, preprocessor_path: Path | str) -> Any:
        """Attempts direct deserialization of frozen preprocessor.joblib without retraining."""
        p = Path(preprocessor_path).resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Preprocessor artifact not found at {p}")

        try:
            preprocessor = joblib.load(p)
            return preprocessor
        except Exception as exc:
            raise FrozenArtifactIncompatibleError(
                f"FROZEN_PREPROCESSOR_ARTIFACT_RUNTIME_INCOMPATIBLE: Failed to load preprocessor from {p}: {exc}"
            ) from exc

    @classmethod
    def load_isolation_forest(cls, if_path: Path | str) -> Any:
        """Attempts direct deserialization of frozen isolation_forest_primary.joblib without retraining."""
        p = Path(if_path).resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Isolation Forest artifact not found at {p}")

        try:
            model = joblib.load(p)
            return model
        except Exception as exc:
            raise FrozenArtifactIncompatibleError(
                f"FROZEN_IF_ARTIFACT_RUNTIME_INCOMPATIBLE: Failed to load Isolation Forest from {p}: {exc}"
            ) from exc

    @classmethod
    def load_autoencoder_module(
        cls,
        checkpoint_path: Path | str,
        layer_dims: list[int] = [115, 64, 32, 64, 115],
        negative_slope: float = 0.1,
    ) -> PyTorchAutoencoderModule:
        """Instantiates the exact frozen PyTorch architecture and loads frozen state dict to CPU."""
        p = Path(checkpoint_path).resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Autoencoder checkpoint artifact not found at {p}")

        try:
            module = PyTorchAutoencoderModule(layer_dims=layer_dims, negative_slope=negative_slope)
            state_dict = torch.load(p, map_location="cpu")
            module.load_state_dict(state_dict)
            module.eval()
            return module
        except Exception as exc:
            raise FrozenArtifactIncompatibleError(
                f"FROZEN_AE_ARTIFACT_RUNTIME_INCOMPATIBLE: Failed to load Autoencoder checkpoint from {p}: {exc}"
            ) from exc

    @staticmethod
    def compare_numeric_arrays(
        name: str,
        arm64_arr: np.ndarray,
        x86_arr: np.ndarray,
    ) -> NumericArrayComparison:
        """Computes Pass A descriptive deltas between ARM64 output and x86 reference array."""
        arm_flat = np.asarray(arm64_arr, dtype=np.float64).ravel()
        x86_flat = np.asarray(x86_arr, dtype=np.float64).ravel()

        if arm_flat.shape != x86_flat.shape:
            raise ValueError(f"Array shape mismatch for {name}: ARM64 {arm_flat.shape} vs x86 {x86_flat.shape}")

        count = len(arm_flat)
        exact_matches = int(np.sum(arm_flat == x86_flat))
        abs_diffs = np.abs(arm_flat - x86_flat)

        max_abs = float(np.max(abs_diffs))
        mean_abs = float(np.mean(abs_diffs))
        p50_abs = float(np.percentile(abs_diffs, 50))
        p95_abs = float(np.percentile(abs_diffs, 95))
        p99_abs = float(np.percentile(abs_diffs, 99))

        # Relative diff where denominator is non-zero
        nonzero_mask = np.abs(x86_flat) > 0.0
        if np.any(nonzero_mask):
            rel_diffs = abs_diffs[nonzero_mask] / np.abs(x86_flat[nonzero_mask])
            max_rel = float(np.max(rel_diffs))
        else:
            max_rel = 0.0

        return NumericArrayComparison(
            name=name,
            count=count,
            exact_matches=exact_matches,
            max_abs_delta=max_abs,
            mean_abs_delta=mean_abs,
            p50_abs_delta=p50_abs,
            p95_abs_delta=p95_abs,
            p99_abs_delta=p99_abs,
            max_relative_delta=max_rel,
        )

    @staticmethod
    def compare_binary_decisions(
        name: str,
        arm64_decisions: np.ndarray,
        x86_decisions: np.ndarray,
    ) -> BinaryDecisionComparison:
        """Computes exact decision agreements and mismatches."""
        arm_d = np.asarray(arm64_decisions, dtype=int).ravel()
        x86_d = np.asarray(x86_decisions, dtype=int).ravel()

        if arm_d.shape != x86_d.shape:
            raise ValueError(f"Decision shape mismatch for {name}: ARM64 {arm_d.shape} vs x86 {x86_d.shape}")

        count = len(arm_d)
        agreement = int(np.sum(arm_d == x86_d))
        mismatch = count - agreement

        return BinaryDecisionComparison(
            name=name,
            count=count,
            agreement_count=agreement,
            mismatch_count=mismatch,
        )

    def evaluate_pass_a(
        self,
        arm64_outputs: dict[str, Any],
        x86_reference: dict[str, Any],
        epsilon: float | None = None,
    ) -> PassADescriptiveMetrics:
        """Executes Pass A descriptive comparison. Reject any attempt to supply or accept an epsilon threshold."""
        if epsilon is not None:
            raise ValueError(
                "Supplying an epsilon tolerance parameter is PROHIBITED during Pass A descriptive evaluation. "
                "Pass A only measures exact numerical deltas descriptively."
            )

        numeric_comps: list[NumericArrayComparison] = []
        decision_comps: list[BinaryDecisionComparison] = []

        # 1. Compare preprocessed features
        if "preprocessed_features" in arm64_outputs and "preprocessed_features" in x86_reference:
            numeric_comps.append(
                self.compare_numeric_arrays(
                    "preprocessed_features",
                    np.array(arm64_outputs["preprocessed_features"]),
                    np.array(x86_reference["preprocessed_features"]),
                )
            )

        # 2. Compare Isolation Forest scores and decisions
        if "isolation_forest" in arm64_outputs and "isolation_forest" in x86_reference:
            arm_if = arm64_outputs["isolation_forest"]
            x86_if = x86_reference["isolation_forest"]
            numeric_comps.append(
                self.compare_numeric_arrays(
                    "if_scores",
                    np.array(arm_if["if_scores"]),
                    np.array(x86_if["if_scores"]),
                )
            )
            decision_comps.append(
                self.compare_binary_decisions(
                    "if_decisions",
                    np.array(arm_if["if_decisions"]),
                    np.array(x86_if["if_decisions"]),
                )
            )

        # 3. Compare Autoencoder seeds
        arm_ae_seeds = arm64_outputs.get("autoencoder_seeds", {})
        x86_ae_seeds = x86_reference.get("autoencoder_seeds", {})

        for seed_str, x86_seed_data in x86_ae_seeds.items():
            if seed_str in arm_ae_seeds:
                arm_seed_data = arm_ae_seeds[seed_str]
                numeric_comps.append(
                    self.compare_numeric_arrays(
                        f"ae_scores_seed_{seed_str}",
                        np.array(arm_seed_data["ae_scores"]),
                        np.array(x86_seed_data["ae_scores"]),
                    )
                )
                decision_comps.append(
                    self.compare_binary_decisions(
                        f"ae_decisions_seed_{seed_str}",
                        np.array(arm_seed_data["ae_decisions"]),
                        np.array(x86_seed_data["ae_decisions"]),
                    )
                )
                decision_comps.append(
                    self.compare_binary_decisions(
                        f"or_decisions_seed_{seed_str}",
                        np.array(arm_seed_data["or_decisions"]),
                        np.array(x86_seed_data["or_decisions"]),
                    )
                )
                decision_comps.append(
                    self.compare_binary_decisions(
                        f"and_decisions_seed_{seed_str}",
                        np.array(arm_seed_data["and_decisions"]),
                        np.array(x86_seed_data["and_decisions"]),
                    )
                )

        # Determine bit-exactness
        all_numeric_exact = all(nc.max_abs_delta == 0.0 for nc in numeric_comps)
        all_decisions_exact = all(dc.mismatch_count == 0 for dc in decision_comps)
        is_bit_exact = all_numeric_exact and all_decisions_exact

        classification = (
            "ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE"
            if is_bit_exact
            else "NUMERICAL_DRIFT_OBSERVED_REQUIRES_TOLERANCE_GOVERNANCE"
        )

        return PassADescriptiveMetrics(
            overall_classification=classification,
            numeric_comparisons=numeric_comps,
            decision_comparisons=decision_comps,
            is_bit_exact=is_bit_exact,
            final_test_rows_accessed=0,
        )

    def create_attempt_dir(self, output_root: Path | str, experiment_id: str, attempt_id: str = "attempt_001") -> Path:
        """Ensures attempt directories are strictly append-only and blocks overwrite."""
        target_dir = Path(output_root).resolve() / experiment_id / attempt_id
        if target_dir.exists():
            raise EvidenceOverwriteBlockedError(
                f"Attempt directory already exists at {target_dir}. Overwriting existing attempts is prohibited."
            )
        target_dir.mkdir(parents=True, exist_ok=False)
        return target_dir
