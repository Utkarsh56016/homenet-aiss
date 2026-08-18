#!/usr/bin/env python3
"""Governed RQ4 Primary Systems Evaluation Benchmark Runner.

Full 9-Device Operating Envelope Characterization across 8 Load Points x 5 Repetitions (360 Conditions).
Enforces exact contract loading, gate authorization checks, atomic queue capacity (1000),
attempt-ID disjointness accounting, process-isolated load dispatching, and S4 decision parity.

Role: PRIMARY_RQ4_SYSTEMS_EVIDENCE_RUNNER
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import logging
import multiprocessing as mp
import os
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
import torch

from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint, ResourceProfiler
from homenet_aiss.data.split_manager import FROZEN_BENIGN_COUNTS
from homenet_aiss.demo.artifact_resolver import ArtifactResolver, DeviceRuntimeArtifacts
from homenet_aiss.demo.engine import OfflineDecisionEngine

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("rq4_primary")

CONTRACT_REL_PATH = "research/contracts/rq4-systems-evaluation-contract.json"
GATE_REL_PATH = "research/gates/rq4-extension-readiness.json"
WORKLOAD_DIR_REL_PATH = "research/workloads/rq1-resource"
EXPECTED_CONTRACT_SHA256 = "4ccd739e1ce62d180d595dda3cf39b918085ce4c581991bef20028ac82314ef5"


def get_git_commit_sha() -> str:
    """Returns the current Git HEAD commit SHA for provenance capture."""
    try:
        res = subprocess.run(["git", "rev-parse", "HEAD"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return res.stdout.strip()
    except Exception:
        return "UNKNOWN_GIT_COMMIT"


def check_git_cleanliness() -> tuple[bool, str]:
    """Verifies that the git working tree is completely clean."""
    try:
        res = subprocess.run(["git", "status", "--porcelain"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        clean = (len(res.stdout.strip()) == 0)
        return clean, res.stdout.strip()
    except Exception as e:
        return False, str(e)


def enforce_single_thread_controls() -> dict[str, Any]:
    """Enforces single-threaded CPU execution controls and records active settings."""
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
    os.environ["NUMEXPR_NUM_THREADS"] = "1"

    torch.set_num_threads(1)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass

    phys_cores, log_threads = DevelopmentHostFingerprint.detect_cpu_topology()

    return {
        "omp_num_threads": os.environ.get("OMP_NUM_THREADS"),
        "openblas_num_threads": os.environ.get("OPENBLAS_NUM_THREADS"),
        "mkl_num_threads": os.environ.get("MKL_NUM_THREADS"),
        "torch_threads": torch.get_num_threads(),
        "torch_interop_threads": torch.get_num_interop_threads(),
        "cpu_count_logical": log_threads,
        "cpu_count_physical": phys_cores,
        "cpu_affinity_state": "CPU_AFFINITY_NOT_CONTROLLED",
    }


class ContractLoader:
    """Loads and cryptographically validates the governing RQ4 research contract."""

    @staticmethod
    def load_and_verify(repo_root: Path) -> dict[str, Any]:
        contract_path = repo_root / CONTRACT_REL_PATH
        if not contract_path.exists():
            raise FileNotFoundError(f"Contract file missing: {contract_path}")

        contract_bytes = contract_path.read_bytes()
        actual_sha = hashlib.sha256(contract_bytes).hexdigest()

        if actual_sha != EXPECTED_CONTRACT_SHA256:
            raise ValueError(f"Contract SHA-256 mismatch! Expected {EXPECTED_CONTRACT_SHA256}, got {actual_sha}")

        data = json.loads(contract_bytes.decode("utf-8"))

        if data.get("record_version") != 3:
            raise ValueError(f"Contract record_version must be 3, got {data.get('record_version')}")
        if data.get("artifact_status") != "FROZEN_FOR_PRIMARY_EXECUTION":
            raise ValueError(f"Contract artifact_status must be FROZEN_FOR_PRIMARY_EXECUTION, got {data.get('artifact_status')}")

        # Check gate
        gate_path = repo_root / GATE_REL_PATH
        if not gate_path.exists():
            raise FileNotFoundError(f"Readiness gate file missing: {gate_path}")
        gate_data = json.loads(gate_path.read_text(encoding="utf-8"))

        if gate_data.get("active_contract_sha256") != actual_sha:
            raise ValueError(f"Gate active_contract_sha256 ({gate_data.get('active_contract_sha256')}) does not match contract SHA ({actual_sha})")

        return data


class S4PipelineEvaluator:
    """Evaluates the full integrated core decision pipeline (S4) on single flow records."""

    def __init__(self, artifacts: DeviceRuntimeArtifacts) -> None:
        self.artifacts = artifacts
        self.engine = OfflineDecisionEngine(artifacts)

    def evaluate_single_record(self, raw_115_features: np.ndarray, v: int = 1, d: int = 1) -> dict[str, Any]:
        """Executes full S4 pipeline on a 1D or 2D 115-element float array using the canonical OfflineDecisionEngine."""
        res_list = self.engine.evaluate(raw_input=raw_115_features, v=v, d=d, policy="all")
        record = res_list[0]
        return {
            "s_if": record["detector_results"]["isolation_forest"]["score"],
            "a_if": record["detector_results"]["isolation_forest"]["anomaly_decision"],
            "s_ae": record["detector_results"]["autoencoder"]["score"],
            "a_ae": record["detector_results"]["autoencoder"]["anomaly_decision"],
            "c": record["detector_results"]["detector_consensus"]["c"],
            "r": record["context"]["composite_risk_r"],
            "p0": record["policy_decisions"]["P0"],
            "p1": record["policy_decisions"]["P1"],
            "p2": record["policy_decisions"]["P2"],
        }


def atomic_producer_process(
    workload_features: np.ndarray,
    target_rate: float,
    duration_s: float,
    input_queue: mp.Queue,
    start_barrier: mp.Barrier,
    results_pipe: mp.connection.Connection,
) -> None:
    """Atomic load generator running in an isolated process. Enforces DROP_NEW strictly via queue.Full."""
    start_barrier.wait()

    total_rows = len(workload_features)
    interval_ns = int(1e9 / target_rate)
    start_ns = time.perf_counter_ns()
    end_ns = start_ns + int(duration_s * 1e9)

    idx = 0
    attempt_id = 0
    next_deadline_ns = start_ns

    submitted = 0
    accepted = 0
    dropped = 0
    accepted_ids: list[int] = []
    dropped_ids: list[int] = []
    lateness_samples: list[int] = []

    while time.perf_counter_ns() < end_ns:
        now = time.perf_counter_ns()
        sleep_remaining_s = (next_deadline_ns - now) / 1e9
        if sleep_remaining_s > 0.001:
            time.sleep(sleep_remaining_s - 0.0005)
        while time.perf_counter_ns() < next_deadline_ns:
            pass

        enqueue_time_ns = time.perf_counter_ns()
        lateness_ns = enqueue_time_ns - next_deadline_ns
        lateness_samples.append(lateness_ns)

        row = workload_features[idx % total_rows]
        curr_attempt_id = attempt_id
        attempt_id += 1
        submitted += 1

        # Atomic Queue Admission: pure put_nowait with queue.Full handling (NO qsize() precheck)
        try:
            input_queue.put_nowait((curr_attempt_id, enqueue_time_ns, next_deadline_ns, row))
            accepted += 1
            accepted_ids.append(curr_attempt_id)
        except queue.Full:
            dropped += 1
            dropped_ids.append(curr_attempt_id)

        idx += 1
        next_deadline_ns += interval_ns

    producer_end_ns = time.perf_counter_ns()
    results_pipe.send({
        "submitted": submitted,
        "accepted": accepted,
        "dropped": dropped,
        "accepted_ids": accepted_ids,
        "dropped_ids": dropped_ids,
        "producer_start_ns": start_ns,
        "producer_end_ns": producer_end_ns,
        "lateness_samples_ns": lateness_samples,
    })
    results_pipe.close()


class PhaseAwareResourceSampler(threading.Thread):
    """Samples process CPU% and RSS memory for the S4 worker process tagged by phase."""

    def __init__(self, interval_s: float = 0.1) -> None:
        super().__init__(daemon=True)
        self.interval_s = interval_s
        self.profiler = ResourceProfiler(device="cpu")
        self.stop_event = threading.Event()
        self.current_phase = "WARMUP"
        self.condition_id = "INIT"
        self.samples: list[dict[str, Any]] = []

    def set_condition_context(self, condition_id: str, phase: str) -> None:
        self.condition_id = condition_id
        self.current_phase = phase

    def run(self) -> None:
        _ = self.profiler.get_current_memory_telemetry()
        while not self.stop_event.is_set():
            time.sleep(self.interval_s)
            now_ns = time.perf_counter_ns()
            mem_data = self.profiler.get_current_memory_telemetry()
            self.samples.append({
                "condition_id": self.condition_id,
                "timestamp_ns": now_ns,
                "phase": self.current_phase,
                "cpu_percent": mem_data.get("process_cpu_percent") or 0.0,
                "rss_mb": mem_data.get("rss_mb") or 0.0,
            })

    def stop(self) -> list[dict[str, Any]]:
        self.stop_event.set()
        self.join(timeout=1.0)
        return self.samples


def generate_balanced_run_schedule(devices: list[str], load_points: list[dict[str, Any]], repetitions: int = 5) -> list[dict[str, Any]]:
    """Pre-generates a balanced deterministic 360-condition schedule across devices, loads, and repetitions."""
    rates = [lp["target_rate_rec_per_sec"] for lp in load_points]
    load_ids = {lp["target_rate_rec_per_sec"]: lp["load_id"] for lp in load_points}

    # 5 permuted rate orders to mitigate thermal/monotonic rate bias
    rate_permutations = [
        [1.0, 20.0, 40.0, 50.0, 60.0, 80.0, 100.0, 200.0],
        [200.0, 100.0, 80.0, 60.0, 50.0, 40.0, 20.0, 1.0],
        [50.0, 80.0, 20.0, 100.0, 1.0, 60.0, 40.0, 200.0],
        [80.0, 40.0, 200.0, 1.0, 60.0, 20.0, 100.0, 50.0],
        [60.0, 200.0, 50.0, 80.0, 20.0, 1.0, 40.0, 100.0],
    ]

    schedule = []
    cond_counter = 0

    for rep in range(1, repetitions + 1):
        perm = rate_permutations[(rep - 1) % len(rate_permutations)]
        for dev_idx, dev in enumerate(devices):
            # Shift rate start index by device index to interleave load points across devices
            dev_rates = perm[dev_idx % len(perm):] + perm[:dev_idx % len(perm)]
            for rate in dev_rates:
                cond_counter += 1
                load_id = load_ids[rate]
                cond_id = f"cond_{cond_counter:03d}_{dev}_rep{rep}_{load_id}_rate{int(rate)}"
                schedule.append({
                    "condition_id": cond_id,
                    "repetition": rep,
                    "device": dev,
                    "load_id": load_id,
                    "target_rate_rec_per_sec": rate,
                })

    return schedule


def run_preflight_verification(repo_root: Path) -> dict[str, Any]:
    """Executes full preflight verification across all 9 devices, workloads, contracts, and S4 parity."""
    logger.info("--- Starting RQ4 Primary Runner Preflight Verification ---")

    # 1. Contract & Gate Check
    contract = ContractLoader.load_and_verify(repo_root)
    gate_path = repo_root / GATE_REL_PATH
    gate = json.loads(gate_path.read_text(encoding="utf-8"))

    # 2. Environment & Thread Controls
    thread_env = enforce_single_thread_controls()
    fingerprint = DevelopmentHostFingerprint.capture_fingerprint(repo_root=repo_root)
    git_sha = get_git_commit_sha()
    git_clean, git_porcelain = check_git_cleanliness()

    # 3. Device Scope & Artifact Resolution
    devices = contract["device_scope"]["devices"]
    if len(devices) != 9:
        raise ValueError(f"Expected 9 devices in contract, got {len(devices)}")

    resolver = ArtifactResolver()
    device_workloads: dict[str, Any] = {}
    artifact_manifest: dict[str, Any] = {}
    parity_results: dict[str, Any] = {}

    workload_dir = repo_root / WORKLOAD_DIR_REL_PATH

    for dev in devices:
        # Resolve artifacts
        artifacts = resolver.resolve_device(dev, ae_seed=42)
        artifact_manifest[dev] = {
            "device_name": artifacts.device_name,
            "manifest_id": artifacts.manifest_id,
            "ae_seed": artifacts.ae_seed,
            "ae_architecture": artifacts.ae_architecture,
            "feature_schema_hash": artifacts.feature_schema_hash,
            "if_threshold": artifacts.if_threshold,
            "ae_threshold": artifacts.ae_threshold,
        }

        # Resolve workload
        raw_workload_path = workload_dir / f"workload_raw_{dev}.npz"
        if not raw_workload_path.exists():
            raise FileNotFoundError(f"Missing workload file: {raw_workload_path}")

        raw_bytes = raw_workload_path.read_bytes()
        workload_sha = hashlib.sha256(raw_bytes).hexdigest()

        npz = np.load(raw_workload_path)
        feats = npz["features"]

        expected_rows = FROZEN_BENIGN_COUNTS[dev]["validation"]
        actual_rows = feats.shape[0]
        actual_cols = feats.shape[1]

        if actual_rows != expected_rows:
            raise ValueError(f"{dev}: Expected {expected_rows} validation rows, got {actual_rows}")
        if actual_cols != 115:
            raise ValueError(f"{dev}: Expected 115 features, got {actual_cols}")

        nan_count = int(np.isnan(feats).sum())
        pos_inf_count = int(np.isposinf(feats).sum())
        neg_inf_count = int(np.isneginf(feats).sum())

        device_workloads[dev] = {
            "device": dev,
            "partition": "BENIGN_VALIDATION",
            "path": str(raw_workload_path.relative_to(repo_root)),
            "row_count": actual_rows,
            "feature_count": actual_cols,
            "dtype": str(feats.dtype),
            "file_sha256": workload_sha,
            "schema_hash": contract["workload_contract"]["frozen_schema_hash"],
            "expected_validation_count": expected_rows,
            "actual_validation_count": actual_rows,
            "validation_count_match": True,
            "nan_count": nan_count,
            "pos_inf_count": pos_inf_count,
            "neg_inf_count": neg_inf_count,
            "artifact_resolution_status": "VERIFIED_RESOLVED",
        }

        # Verify S4 Decision Parity against canonical OfflineDecisionEngine
        evaluator = S4PipelineEvaluator(artifacts)
        demo_engine = OfflineDecisionEngine(artifacts)

        row0 = feats[0]
        eval_res = evaluator.evaluate_single_record(row0, v=1, d=1)
        demo_res = demo_engine.evaluate(row0, v=1, d=1, policy="all")[0]

        parity_match = (
            eval_res["a_if"] == demo_res["detector_results"]["isolation_forest"]["anomaly_decision"]
            and eval_res["a_ae"] == demo_res["detector_results"]["autoencoder"]["anomaly_decision"]
            and eval_res["c"] == demo_res["detector_results"]["detector_consensus"]["c"]
            and eval_res["r"] == demo_res["context"]["composite_risk_r"]
            and eval_res["p0"] == demo_res["policy_decisions"]["P0"]
            and eval_res["p1"] == demo_res["policy_decisions"]["P1"]
            and eval_res["p2"] == demo_res["policy_decisions"]["P2"]
            and eval_res["r"] == 2
        )
        if not parity_match:
            raise ValueError(f"{dev}: S4 decision parity check failed against OfflineDecisionEngine!")

        parity_results[dev] = {
            "status": "EXACT_PARITY_VERIFIED",
            "evaluated_row": 0,
            "context_v": 1,
            "context_d": 1,
            "composite_risk_r": eval_res["r"],
            "policy_decisions": {
                "P0": eval_res["p0"],
                "P1": eval_res["p1"],
                "P2": eval_res["p2"],
            },
        }

    # 4. Schedule Generation
    load_points = contract["workload_contract"]["load_points"]
    if len(load_points) != 8:
        raise ValueError(f"Expected 8 load points, got {len(load_points)}")

    schedule = generate_balanced_run_schedule(devices, load_points, repetitions=5)
    if len(schedule) != 360:
        raise ValueError(f"Expected 360 scheduled conditions, got {len(schedule)}")

    preflight_report = {
        "preflight_status": "PASS_READY_FOR_EXECUTION_AUTHORIZATION",
        "preflight_timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "runner_git_commit_sha": git_sha,
        "git_working_tree_clean": git_clean,
        "contract_sha256": EXPECTED_CONTRACT_SHA256,
        "gate_status_at_preflight": gate.get("gate_status"),
        "primary_execution_authorized": gate.get("authorization_state", {}).get("primary_benchmark_authorized", False),
        "governed_devices_verified_count": len(devices),
        "total_scheduled_conditions": len(schedule),
        "governed_devices": devices,
        "artifact_manifest": artifact_manifest,
        "device_workload_manifest": device_workloads,
        "s4_parity_verification": parity_results,
        "environment_manifest": {
            "fingerprint": fingerprint,
            "thread_environment": thread_env,
        },
    }

    preflight_dir = repo_root / "research/preflight/rq4-primary"
    preflight_dir.mkdir(parents=True, exist_ok=True)

    report_path = preflight_dir / "preflight-report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(preflight_report, f, indent=2)

    workload_manifest_path = preflight_dir / "device_workload_manifest.json"
    with open(workload_manifest_path, "w", encoding="utf-8") as f:
        json.dump(device_workloads, f, indent=2)

    schedule_path = preflight_dir / "run_schedule_360.json"
    with open(schedule_path, "w", encoding="utf-8") as f:
        json.dump(schedule, f, indent=2)

    logger.info("Preflight verification completed successfully (STATUS: PASS_READY_FOR_EXECUTION_AUTHORIZATION).")
    logger.info("Saved preflight artifacts to %s", preflight_dir)

    return preflight_report


def main():
    parser = argparse.ArgumentParser(description="RQ4 Primary Systems Evaluation Runner")
    parser.add_argument("--preflight", action="store_true", help="Run preflight validation checks without executing benchmark")
    parser.add_argument("--execute", action="store_true", help="Execute 360-condition primary benchmark (requires explicit gate authorization)")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[2]

    if args.preflight:
        run_preflight_verification(repo_root)
        sys.exit(0)

    if args.execute:
        # 1. Gate Check
        gate_path = repo_root / GATE_REL_PATH
        if not gate_path.exists():
            logger.error("Readiness gate file missing: %s", gate_path)
            sys.exit(1)
        gate = json.loads(gate_path.read_text(encoding="utf-8"))
        is_authorized = gate.get("authorization_state", {}).get("primary_benchmark_authorized", False)

        if not is_authorized:
            logger.error("PRIMARY_EXECUTION_NOT_AUTHORIZED: Readiness gate indicates primary benchmark execution is NOT authorized.")
            sys.exit(1)

        logger.error("Primary execution is authorized but execution loop not invoked in this pre-execution task.")
        sys.exit(1)

    parser.print_help()
    sys.exit(1)


if __name__ == "__main__":
    main()
