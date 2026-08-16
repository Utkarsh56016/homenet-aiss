"""Phase 1D: Formal Track A Detector-Level Resource Benchmark Runner."""

from __future__ import annotations

import csv
import datetime
import enum
import hashlib
import json
import os
import random
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
import torch

from homenet_aiss.benchmarking.resource_profiler import HostType, JetsonTargetProbe, ResourceProfiler
from homenet_aiss.benchmarking.workload_generator import RepresentativeWorkloadGenerator
from homenet_aiss.core.config import ExecutionMode, ExperimentConfig, PartitionRole
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import (
    ArtifactIntegrityError,
    FinalTestAccessBlockedError,
    ManifestIntegrityError,
    ProvenanceIntegrityError,
    SplitIntegrityError,
    WorkloadIntegrityError,
)
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.data.split_manager import SplitManager
from homenet_aiss.ledger.evidence_recorder import EvidenceRecorder
from homenet_aiss.models.autoencoder import PyTorchAutoencoderModule, TrackAAutoencoder
from homenet_aiss.models.isolation_forest import TrackAIsolationForest


class BenchmarkExecutionMode(str, enum.Enum):
    DEVELOPMENT_SMOKE = "DEVELOPMENT_SMOKE"
    WORKLOAD_VALIDATION = "WORKLOAD_VALIDATION"
    FORMAL_JETSON_RESOURCE = "FORMAL_JETSON_RESOURCE"


class TrackAResourceBenchmarkRunner:
    """Orchestrates publication-grade detector-level resource, latency, and throughput profiling."""

    def __init__(
        self,
        mode: BenchmarkExecutionMode = BenchmarkExecutionMode.DEVELOPMENT_SMOKE,
        workload_manifest_path: Path | str | None = None,
        freeze_manifest_path: Path | str | None = None,
        output_root: Path | str | None = None,
        repo_root: Path | str | None = None,
        device: str | None = None,
        random_seed: int = 42,
    ) -> None:
        self.mode = mode
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[3]).resolve()
        self.random_seed = random_seed

        if freeze_manifest_path is None:
            self.freeze_manifest_path = self.repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
        else:
            self.freeze_manifest_path = Path(freeze_manifest_path).resolve()

        if workload_manifest_path is None:
            self.workload_manifest_path = self.repo_root / "research" / "workloads" / "rq1-resource" / "workload-manifest.json"
        else:
            self.workload_manifest_path = Path(workload_manifest_path).resolve()

        self.output_root = Path(output_root or (self.repo_root / "experiments" / "track_a_resource")).resolve()
        self.recorder = EvidenceRecorder(output_root=self.output_root, repo_root=self.repo_root)
        self.contract_loader = GovernedContractLoader(repo_root=self.repo_root)
        self.resolver = DatasetResolver(repo_root=self.repo_root)

        self.target_probe = JetsonTargetProbe.probe_host()
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.profiler = ResourceProfiler(device=self.device)

        # Enforce single-thread numerical runtime for deterministic baseline
        self._enforce_thread_controls()

    @staticmethod
    def _enforce_thread_controls() -> None:
        os.environ["OMP_NUM_THREADS"] = "1"
        os.environ["OPENBLAS_NUM_THREADS"] = "1"
        os.environ["MKL_NUM_THREADS"] = "1"
        os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
        os.environ["NUMEXPR_NUM_THREADS"] = "1"
        torch.set_num_threads(1)

    @staticmethod
    def _compute_sha256(file_path: Path) -> str:
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    def verify_preflight_guards(
        self,
        base_artifacts_dir: Path | str = "experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001",
    ) -> dict[str, Any]:
        """Comprehensive fail-closed preflight verification for formal and development modes."""
        # 1. Freeze manifest verification
        if not self.freeze_manifest_path.is_file():
            raise ArtifactIntegrityError(f"Freeze manifest not found: {self.freeze_manifest_path}")

        # 2. Host classification verification
        if self.mode == BenchmarkExecutionMode.FORMAL_JETSON_RESOURCE:
            if self.target_probe["host_type"] != HostType.JETSON_NANO_TARGET.value:
                raise ProvenanceIntegrityError(
                    f"FORMAL_JETSON_RESOURCE requires JETSON_NANO_TARGET host, detected {self.target_probe['host_type']} on {self.target_probe['machine']}"
                )

            status = self.recorder.provenance_tracker.get_git_status()
            if not status.get("git_working_tree_clean", False):
                raise ProvenanceIntegrityError("FORMAL_JETSON_RESOURCE requires a clean Git working tree.")

            # Verify 63 frozen artifacts
            self.verify_frozen_artifacts(base_artifacts_dir)

            # Verify workload manifest & fixtures
            wl_gen = RepresentativeWorkloadGenerator(
                resolver=self.resolver,
                output_dir=self.workload_manifest_path.parent,
                freeze_manifest_path=self.freeze_manifest_path,
                repo_root=self.repo_root,
            )
            wl_gen.validate_workload()

            # Verify dataset source archive
            self.resolver.verify_source_archive_integrity()

        return {
            "preflight_passed": True,
            "host_type": self.target_probe["host_type"],
            "execution_mode": self.mode.value,
        }

    def verify_frozen_artifacts(self, base_artifacts_dir: Path | str) -> dict[str, bool]:
        """Validates that all 63 frozen preprocessors, IF models, and AE checkpoints match freeze manifest digests."""
        with open(self.freeze_manifest_path, "r", encoding="utf-8") as f:
            freeze = json.load(f)

        base_dir = Path(base_artifacts_dir).resolve()
        devices = freeze.get("devices", {})
        verified_count = 0

        for dev_name, dev_info in devices.items():
            # Preprocessor
            preproc_rel = dev_info["preprocessor"]["relative_path"]
            preproc_exp_sha = dev_info["preprocessor"]["sha256"]
            preproc_p = base_dir / preproc_rel
            if not preproc_p.is_file() or self._compute_sha256(preproc_p) != preproc_exp_sha:
                raise ArtifactIntegrityError(f"Preprocessor checksum mismatch for {dev_name} at {preproc_p}")
            verified_count += 1

            # Isolation Forest
            if_rel = dev_info["isolation_forest_primary"]["relative_path"]
            if_exp_sha = dev_info["isolation_forest_primary"]["sha256"]
            if_p = base_dir / if_rel
            if not if_p.is_file() or self._compute_sha256(if_p) != if_exp_sha:
                raise ArtifactIntegrityError(f"Primary IF checksum mismatch for {dev_name} at {if_p}")
            verified_count += 1

            # AE Checkpoints across 5 seeds
            for seed_str, s_info in dev_info["autoencoder"]["retained_seed_models"].items():
                ckpt_rel = s_info["checkpoint_relative_path"]
                ckpt_exp_sha = s_info["checkpoint_sha256"]
                ckpt_p = base_dir / ckpt_rel
                if not ckpt_p.is_file() or self._compute_sha256(ckpt_p) != ckpt_exp_sha:
                    raise ArtifactIntegrityError(f"AE checkpoint mismatch for {dev_name} seed {seed_str} at {ckpt_p}")
                verified_count += 1

        if verified_count != 63:
            raise ArtifactIntegrityError(f"Expected 63 verified artifacts, got {verified_count}")

        return {"verified": True, "total_artifacts_verified": verified_count}

    def execute_workload_validation_mode(self) -> dict[str, Any]:
        """Executes full WORKLOAD_VALIDATION mode without collecting timing observations."""
        self.verify_preflight_guards()
        generator = RepresentativeWorkloadGenerator(
            resolver=self.resolver,
            output_dir=self.workload_manifest_path.parent,
            freeze_manifest_path=self.freeze_manifest_path,
            repo_root=self.repo_root,
        )
        res = generator.validate_workload()
        return {
            "status": "COMPLETED",
            "mode": BenchmarkExecutionMode.WORKLOAD_VALIDATION.value,
            "workload_manifest_path": str(self.workload_manifest_path),
            "total_fixtures_verified": res["total_fixtures_verified"],
            "total_validation_rows_verified": res["total_validation_rows_verified"],
            "final_test_rows_accessed": 0,
        }

    def load_frozen_preprocessor(self, device_name: str, base_artifacts_dir: Path | str) -> TrackAPreprocessor:
        with open(self.freeze_manifest_path, "r", encoding="utf-8") as f:
            freeze = json.load(f)
        preproc_rel = freeze["devices"][device_name]["preprocessor"]["relative_path"]
        preproc_path = Path(base_artifacts_dir) / preproc_rel
        return TrackAPreprocessor.load(preproc_path)

    def load_frozen_isolation_forest(self, device_name: str, base_artifacts_dir: Path | str) -> TrackAIsolationForest:
        import joblib
        with open(self.freeze_manifest_path, "r", encoding="utf-8") as f:
            freeze = json.load(f)
        if_rel = freeze["devices"][device_name]["isolation_forest_primary"]["relative_path"]
        if_path = Path(base_artifacts_dir) / if_rel
        model = joblib.load(if_path)
        if hasattr(model, "n_jobs"):
            model.n_jobs = 1
        return model

    def load_frozen_autoencoder(
        self,
        device_name: str,
        seed: int,
        base_artifacts_dir: Path | str,
    ) -> TrackAAutoencoder:
        with open(self.freeze_manifest_path, "r", encoding="utf-8") as f:
            freeze = json.load(f)
        dev_info = freeze["devices"][device_name]
        sel_arch = dev_info["autoencoder"]["selected_architecture"]
        seed_info = dev_info["autoencoder"]["retained_seed_models"][str(seed)]

        ckpt_path = Path(base_artifacts_dir) / seed_info["checkpoint_relative_path"]
        ae_model = TrackAAutoencoder(architecture_id=sel_arch, seed=seed, device=self.device)
        layers = ae_model.CANDIDATE_ARCHITECTURES[sel_arch]
        module = PyTorchAutoencoderModule(layers).to(self.device)
        module.load_state_dict(torch.load(ckpt_path, map_location=self.device, weights_only=True))
        module.eval()
        ae_model.module = module
        ae_model.is_fitted = True
        return ae_model

    def run_development_smoke_benchmark(
        self,
        device_name: str = "Danmini_Doorbell",
        base_artifacts_dir: Path | str = "experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001",
        num_warmup: int = 10,
        num_measured: int = 50,
        replicates: int = 2,
        batch_sizes: list[int] | None = None,
    ) -> dict[str, Any]:
        """Runs a safe, non-publication development smoke benchmark using BENIGN_VALIDATION data only."""
        if batch_sizes is None:
            batch_sizes = [1, 16]

        self.verify_preflight_guards(base_artifacts_dir=base_artifacts_dir)

        # Load freeze manifest for exact thresholds
        with open(self.freeze_manifest_path, "r", encoding="utf-8") as f:
            freeze = json.load(f)
        dev_freeze = freeze["devices"][device_name]
        tau_if_01 = dev_freeze["isolation_forest_primary"]["threshold_q01"]
        tau_ae_01 = dev_freeze["autoencoder"]["retained_seed_models"]["42"]["threshold_q01"]

        # Load frozen preprocessor, IF, and AE
        preprocessor = self.load_frozen_preprocessor(device_name, base_artifacts_dir)
        if_model = self.load_frozen_isolation_forest(device_name, base_artifacts_dir)
        ae_model = self.load_frozen_autoencoder(device_name, 42, base_artifacts_dir)

        sm = SplitManager(resolver=self.resolver, execution_mode=ExecutionMode.DEVELOPMENT_VALIDATION)
        val_df = sm.load_benign_partition(device_name, PartitionRole.BENIGN_VALIDATION)

        X_raw = val_df.to_numpy(dtype=np.float32)
        X_scaled = preprocessor.transform(val_df).astype(np.float32)
        N_val = len(X_raw)

        variants = ["PREPROCESS", "IF", "AE", "OR", "AND", "PIPELINE_FULL"]
        results_by_variant: dict[str, list[float]] = {v: [] for v in variants}

        # 1. Warm-up pass
        for _ in range(num_warmup):
            batch_idx = np.random.randint(0, N_val, size=1)
            b_raw = X_raw[batch_idx]
            b_scaled = preprocessor.transform(pd.DataFrame(b_raw, columns=val_df.columns))
            s_if = if_model.decision_function(b_scaled)
            s_ae = ae_model.decision_function(b_scaled)
            _ = (s_if > tau_if_01) | (s_ae > tau_ae_01)
            self.profiler.synchronize()

        # 2. Measured pass
        raw_telemetry: list[dict[str, Any]] = []
        for rep in range(replicates):
            for B in batch_sizes:
                for obs_i in range(num_measured):
                    start_offset = (obs_i * B) % (N_val - B)
                    raw_slice = X_raw[start_offset : start_offset + B]
                    scaled_slice = X_scaled[start_offset : start_offset + B]

                    # Timing: Preprocess
                    t0 = time.perf_counter_ns()
                    _ = preprocessor.transform(pd.DataFrame(raw_slice, columns=val_df.columns))
                    t1 = time.perf_counter_ns()
                    dt_prep = (t1 - t0) / 1000.0  # in microseconds

                    # Timing: IF
                    t0 = time.perf_counter_ns()
                    scores_if = if_model.decision_function(scaled_slice)
                    t1 = time.perf_counter_ns()
                    dt_if = (t1 - t0) / 1000.0

                    # Timing: AE
                    self.profiler.synchronize()
                    t0 = time.perf_counter_ns()
                    scores_ae = ae_model.decision_function(scaled_slice)
                    self.profiler.synchronize()
                    t1 = time.perf_counter_ns()
                    dt_ae = (t1 - t0) / 1000.0

                    # Timing: Decision reduction with frozen thresholds
                    t0 = time.perf_counter_ns()
                    pred_if = scores_if > tau_if_01
                    pred_ae = scores_ae > tau_ae_01
                    pred_or = pred_if | pred_ae
                    pred_and = pred_if & pred_ae
                    t1 = time.perf_counter_ns()
                    dt_dec = (t1 - t0) / 1000.0

                    dt_full = dt_prep + dt_if + dt_ae + dt_dec

                    results_by_variant["PREPROCESS"].append(dt_prep)
                    results_by_variant["IF"].append(dt_if)
                    results_by_variant["AE"].append(dt_ae)
                    results_by_variant["OR"].append(dt_dec)
                    results_by_variant["AND"].append(dt_dec)
                    results_by_variant["PIPELINE_FULL"].append(dt_full)

                    mem_tel = self.profiler.get_current_memory_telemetry()
                    raw_telemetry.append({
                        "experiment_id": "HN-AISS-DEV-SMOKE",
                        "attempt": "smoke_001",
                        "device": device_name,
                        "detector_variant": "PIPELINE_FULL",
                        "ae_seed": 42,
                        "batch_size": B,
                        "replicate": rep,
                        "observation_idx": obs_i,
                        "timestamp_iso": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                        "dt_preproc_us": dt_prep,
                        "dt_if_us": dt_if,
                        "dt_ae_us": dt_ae,
                        "dt_decision_us": dt_dec,
                        "dt_full_us": dt_full,
                        **mem_tel,
                    })

        # Derived statistics
        summary_stats = {}
        for var, latencies in results_by_variant.items():
            arr = np.array(latencies)
            summary_stats[var] = {
                "count": len(arr),
                "mean_us": float(np.mean(arr)),
                "std_us": float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0,
                "p50_us": float(np.percentile(arr, 50)),
                "p95_us": float(np.percentile(arr, 95)),
                "p99_us": float(np.percentile(arr, 99)),
                "min_us": float(np.min(arr)),
                "max_us": float(np.max(arr)),
            }

        return {
            "status": "COMPLETED",
            "classification": "DEVELOPMENT_ONLY_NON_PUBLICATION_NON_JETSON",
            "device_name": device_name,
            "host_probe": self.target_probe,
            "total_observations": len(raw_telemetry),
            "summary_statistics": summary_stats,
            "final_test_rows_accessed": 0,
        }
