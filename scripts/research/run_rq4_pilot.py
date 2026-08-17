#!/usr/bin/env python3
"""Governed RQ4 Systems Calibration Pilot Runner (Attempt 002).

Corrected Measurement-Window, Full Drain Accounting, and Process-Isolated Load Generator.
Characterizes throughput, latency distribution, queuing dynamics, resource consumption,
and input-record loss envelope for the integrated HomeNet-AiSS S4 decision pipeline.

Role: PILOT_ONLY (Calibration and Saturation Bracketing).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import multiprocessing as mp
import os
import queue
import sys
import threading
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import torch

from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint, ResourceProfiler
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.demo.artifact_resolver import ArtifactResolver, DeviceRuntimeArtifacts
from homenet_aiss.demo.engine import OfflineDecisionEngine

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("rq4_pilot")


# --- Threading & Environment Controls ---
def enforce_single_thread_controls() -> dict[str, Any]:
    """Enforces single-threaded CPU execution controls and records active settings."""
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
    os.environ["NUMEXPR_NUM_THREADS"] = "1"

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)

    phys_cores, log_threads = DevelopmentHostFingerprint.detect_cpu_topology()

    return {
        "omp_num_threads": os.environ.get("OMP_NUM_THREADS"),
        "openblas_num_threads": os.environ.get("OPENBLAS_NUM_THREADS"),
        "mkl_num_threads": os.environ.get("MKL_NUM_THREADS"),
        "torch_threads": torch.get_num_threads(),
        "torch_interop_threads": torch.get_num_interop_threads(),
        "cpu_count_logical": log_threads,
        "cpu_count_physical": phys_cores,
    }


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


def isolated_producer_process(
    workload_features: np.ndarray,
    target_rate: float,
    duration_s: float,
    input_queue: mp.Queue,
    queue_capacity: int,
    start_barrier: mp.Barrier,
    results_pipe: mp.connection.Connection,
) -> None:
    """Isolated producer running in a dedicated process to avoid GIL contention with inference worker."""
    # Synchronize startup with consumer
    start_barrier.wait()

    total_rows = len(workload_features)
    interval_ns = int(1e9 / target_rate)
    start_ns = time.perf_counter_ns()
    end_ns = start_ns + int(duration_s * 1e9)

    idx = 0
    seq = 0
    next_deadline_ns = start_ns

    submitted = 0
    accepted = 0
    dropped = 0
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
        submitted += 1

        try:
            # Enforce capacity via non-blocking put or queue size check
            if input_queue.qsize() >= queue_capacity:
                dropped += 1
            else:
                input_queue.put_nowait((seq, enqueue_time_ns, row))
                accepted += 1
                seq += 1
        except (queue.Full, Exception):
            dropped += 1

        idx += 1
        next_deadline_ns += interval_ns

    # Send accounting results back to orchestrator
    producer_end_ns = time.perf_counter_ns()
    results_pipe.send({
        "submitted": submitted,
        "accepted": accepted,
        "dropped": dropped,
        "producer_start_ns": start_ns,
        "producer_end_ns": producer_end_ns,
        "lateness_samples_ns": lateness_samples,
    })
    results_pipe.close()


class PhaseAwareResourceSampler(threading.Thread):
    """Samples process CPU% and RSS memory at regular intervals tagged by active execution phase."""

    def __init__(self, interval_s: float = 0.1) -> None:
        super().__init__(daemon=True)
        self.interval_s = interval_s
        self.profiler = ResourceProfiler(device="cpu")
        self.stop_event = threading.Event()
        self.current_phase = "WARMUP"
        self.samples: list[dict[str, Any]] = []

    def set_phase(self, phase: str) -> None:
        self.current_phase = phase

    def run(self) -> None:
        _ = self.profiler.get_current_memory_telemetry()
        while not self.stop_event.is_set():
            time.sleep(self.interval_s)
            now_ns = time.perf_counter_ns()
            mem_data = self.profiler.get_current_memory_telemetry()
            self.samples.append({
                "timestamp_ns": now_ns,
                "phase": self.current_phase,
                "cpu_percent": mem_data.get("process_cpu_percent") or 0.0,
                "rss_mb": mem_data.get("rss_mb") or 0.0,
            })

    def stop(self) -> list[dict[str, Any]]:
        self.stop_event.set()
        self.join(timeout=1.0)
        return self.samples


def run_single_condition_attempt002(
    evaluator: S4PipelineEvaluator,
    workload_features: np.ndarray,
    target_rate: float,
    duration_s: float = 10.0,
    queue_capacity: int = 1000,
    warmup_n: int = 100,
    drain_safety_timeout_s: float = 60.0,
) -> dict[str, Any]:
    """Runs a single load-point benchmark condition with exact measurement window and full drain accounting."""
    # 1. Start Resource Sampler in WARMUP phase
    sampler = PhaseAwareResourceSampler(interval_s=0.1)
    sampler.start()

    # 2. Warmup
    for i in range(warmup_n):
        evaluator.evaluate_single_record(workload_features[i % len(workload_features)])

    # 3. Setup Multiprocessing IPC
    input_queue: mp.Queue = mp.Queue(maxsize=queue_capacity + 500)
    start_barrier = mp.Barrier(2)
    parent_pipe, child_pipe = mp.Pipe()

    # 4. Launch Producer in Isolated Process
    producer_proc = mp.Process(
        target=isolated_producer_process,
        args=(
            workload_features,
            target_rate,
            duration_s,
            input_queue,
            queue_capacity,
            start_barrier,
            child_pipe,
        ),
        daemon=True,
    )
    producer_proc.start()

    # 5. Synchronize Start of MEASUREMENT Phase
    timing_records: list[dict[str, Any]] = []
    processed_seq_ids: list[int] = []
    max_observed_queue = 0

    sampler.set_phase("MEASUREMENT")
    start_barrier.wait()
    measurement_start_ns = time.perf_counter_ns()
    measurement_end_target_ns = measurement_start_ns + int(duration_s * 1e9)

    # 6. Worker Execution Loop (Measurement Window)
    while time.perf_counter_ns() < measurement_end_target_ns:
        try:
            qsize = input_queue.qsize()
            if qsize > max_observed_queue:
                max_observed_queue = qsize
            item = input_queue.get(timeout=0.01)
        except queue.Empty:
            continue

        seq, t_enqueue, row = item
        t_start = time.perf_counter_ns()
        _ = evaluator.evaluate_single_record(row)
        t_end = time.perf_counter_ns()

        phase = "MEASUREMENT" if t_end <= measurement_end_target_ns else "DRAIN"
        timing_records.append({
            "seq": seq,
            "phase": phase,
            "enqueue_ns": t_enqueue,
            "start_ns": t_start,
            "end_ns": t_end,
        })
        processed_seq_ids.append(seq)

    measurement_actual_end_ns = time.perf_counter_ns()
    measurement_duration_s = (measurement_actual_end_ns - measurement_start_ns) / 1e9

    # Wait for producer process to cleanly exit and collect generator accounting
    producer_proc.join(timeout=5.0)
    producer_report = parent_pipe.recv()
    parent_pipe.close()

    submitted = producer_report["submitted"]
    accepted = producer_report["accepted"]
    dropped = producer_report["dropped"]
    lateness_samples = np.array(producer_report["lateness_samples_ns"], dtype=np.int64)

    completed_during_measurement = len([r for r in timing_records if r["phase"] == "MEASUREMENT"])
    queue_depth_at_measurement_end = accepted - completed_during_measurement

    # 7. DRAIN Phase (Drain all remaining accepted items)
    sampler.set_phase("DRAIN")
    drain_start_ns = time.perf_counter_ns()
    drain_deadline = time.time() + drain_safety_timeout_s
    drain_timed_out = False

    while len(timing_records) < accepted:
        if time.time() > drain_deadline:
            drain_timed_out = True
            break
        try:
            qsize = input_queue.qsize()
            if qsize > max_observed_queue:
                max_observed_queue = qsize
            item = input_queue.get(timeout=0.05)
        except queue.Empty:
            if input_queue.empty() and len(timing_records) == accepted:
                break
            continue

        seq, t_enqueue, row = item
        t_start = time.perf_counter_ns()
        _ = evaluator.evaluate_single_record(row)
        t_end = time.perf_counter_ns()

        timing_records.append({
            "seq": seq,
            "phase": "DRAIN",
            "enqueue_ns": t_enqueue,
            "start_ns": t_start,
            "end_ns": t_end,
        })
        processed_seq_ids.append(seq)

    drain_end_ns = time.perf_counter_ns()
    drain_duration_s = (drain_end_ns - drain_start_ns) / 1e9
    resource_samples = sampler.stop()

    post_measurement_completions = len([r for r in timing_records if r["phase"] == "DRAIN"])
    total_processed = len(timing_records)
    residual_queue_final = accepted - total_processed

    # 8. Verify Accounting Invariants
    accounting_status = "VALID"
    accounting_errors = []

    if submitted != accepted + dropped:
        accounting_errors.append(f"submitted ({submitted}) != accepted ({accepted}) + dropped ({dropped})")
    if total_processed != accepted:
        accounting_errors.append(f"total_processed ({total_processed}) != accepted ({accepted})")
    if residual_queue_final != 0:
        accounting_errors.append(f"residual_queue_final ({residual_queue_final}) != 0")
    if len(set(processed_seq_ids)) != len(processed_seq_ids):
        accounting_errors.append("Duplicate processed sequence IDs detected")
    if sorted(processed_seq_ids) != list(range(accepted)):
        accounting_errors.append("Processed sequence IDs do not match exact accepted sequence range")
    if drain_timed_out:
        accounting_errors.append("DRAIN phase exceeded safety timeout")

    if accounting_errors:
        accounting_status = "INVALID"
        logger.error("Condition accounting errors: %s", accounting_errors)

    # 9. Compute Primary Rates & Metrics
    offered_rate = submitted / measurement_duration_s if measurement_duration_s > 0 else 0.0
    measurement_completion_rate = completed_during_measurement / measurement_duration_s if measurement_duration_s > 0 else 0.0
    measurement_drop_rate = dropped / submitted if submitted > 0 else 0.0

    # Timing Populations
    all_service_ns = np.array([r["end_ns"] - r["start_ns"] for r in timing_records], dtype=np.int64)
    meas_queue_wait_ns = np.array([r["start_ns"] - r["enqueue_ns"] for r in timing_records if r["phase"] == "MEASUREMENT"], dtype=np.int64)
    all_queue_wait_ns = np.array([r["start_ns"] - r["enqueue_ns"] for r in timing_records], dtype=np.int64)
    meas_total_ns = np.array([r["end_ns"] - r["enqueue_ns"] for r in timing_records if r["phase"] == "MEASUREMENT"], dtype=np.int64)
    all_total_ns = np.array([r["end_ns"] - r["enqueue_ns"] for r in timing_records], dtype=np.int64)

    # Resource Metrics by Phase
    meas_res = [s for s in resource_samples if s["phase"] == "MEASUREMENT"]
    drain_res = [s for s in resource_samples if s["phase"] == "DRAIN"]

    meas_cpu = [s["cpu_percent"] for s in meas_res if s["cpu_percent"] > 0] or [0.0]
    meas_rss = [s["rss_mb"] for s in meas_res if s["rss_mb"] > 0] or [0.0]

    return {
        "target_offered_rate": target_rate,
        "accounting_status": accounting_status,
        "accounting_errors": accounting_errors,
        "measurement_duration_s": measurement_duration_s,
        "drain_duration_s": drain_duration_s,
        "accounting": {
            "submitted": submitted,
            "accepted": accepted,
            "dropped": dropped,
            "completed_during_measurement": completed_during_measurement,
            "post_measurement_completions": post_measurement_completions,
            "total_processed": total_processed,
            "queue_depth_at_measurement_end": queue_depth_at_measurement_end,
            "residual_queue_final": residual_queue_final,
            "max_observed_queue": max_observed_queue,
        },
        "rates": {
            "actual_offered_rate": offered_rate,
            "measurement_completion_rate": measurement_completion_rate,
            "measurement_drop_rate": measurement_drop_rate,
        },
        "scheduler_lateness_ns": {
            "median": float(np.median(lateness_samples)) if len(lateness_samples) > 0 else 0.0,
            "p95": float(np.percentile(lateness_samples, 95)) if len(lateness_samples) > 0 else 0.0,
            "p99": float(np.percentile(lateness_samples, 99)) if len(lateness_samples) > 0 else 0.0,
            "max": float(np.max(lateness_samples)) if len(lateness_samples) > 0 else 0.0,
        },
        "service_latency_ms": {
            "mean": float(np.mean(all_service_ns) / 1e6) if len(all_service_ns) > 0 else 0.0,
            "median": float(np.median(all_service_ns) / 1e6) if len(all_service_ns) > 0 else 0.0,
            "p95": float(np.percentile(all_service_ns, 95) / 1e6) if len(all_service_ns) > 0 else 0.0,
            "p99": float(np.percentile(all_service_ns, 99) / 1e6) if len(all_service_ns) > 0 else 0.0,
            "max": float(np.max(all_service_ns) / 1e6) if len(all_service_ns) > 0 else 0.0,
        },
        "queue_wait_ms": {
            "measurement_population": {
                "mean": float(np.mean(meas_queue_wait_ns) / 1e6) if len(meas_queue_wait_ns) > 0 else 0.0,
                "median": float(np.median(meas_queue_wait_ns) / 1e6) if len(meas_queue_wait_ns) > 0 else 0.0,
                "p95": float(np.percentile(meas_queue_wait_ns, 95) / 1e6) if len(meas_queue_wait_ns) > 0 else 0.0,
                "p99": float(np.percentile(meas_queue_wait_ns, 99) / 1e6) if len(meas_queue_wait_ns) > 0 else 0.0,
            },
            "all_accepted_population": {
                "mean": float(np.mean(all_queue_wait_ns) / 1e6) if len(all_queue_wait_ns) > 0 else 0.0,
                "median": float(np.median(all_queue_wait_ns) / 1e6) if len(all_queue_wait_ns) > 0 else 0.0,
                "p95": float(np.percentile(all_queue_wait_ns, 95) / 1e6) if len(all_queue_wait_ns) > 0 else 0.0,
                "p99": float(np.percentile(all_queue_wait_ns, 99) / 1e6) if len(all_queue_wait_ns) > 0 else 0.0,
            }
        },
        "total_latency_ms": {
            "measurement_population": {
                "mean": float(np.mean(meas_total_ns) / 1e6) if len(meas_total_ns) > 0 else 0.0,
                "median": float(np.median(meas_total_ns) / 1e6) if len(meas_total_ns) > 0 else 0.0,
                "p95": float(np.percentile(meas_total_ns, 95) / 1e6) if len(meas_total_ns) > 0 else 0.0,
                "p99": float(np.percentile(meas_total_ns, 99) / 1e6) if len(meas_total_ns) > 0 else 0.0,
            },
            "all_accepted_population": {
                "mean": float(np.mean(all_total_ns) / 1e6) if len(all_total_ns) > 0 else 0.0,
                "median": float(np.median(all_total_ns) / 1e6) if len(all_total_ns) > 0 else 0.0,
                "p95": float(np.percentile(all_total_ns, 95) / 1e6) if len(all_total_ns) > 0 else 0.0,
                "p99": float(np.percentile(all_total_ns, 99) / 1e6) if len(all_total_ns) > 0 else 0.0,
            }
        },
        "resources_measurement_phase": {
            "cpu_percent_mean": float(np.mean(meas_cpu)),
            "cpu_percent_peak": float(np.max(meas_cpu)),
            "rss_mb_mean": float(np.mean(meas_rss)),
            "rss_mb_peak": float(np.max(meas_rss)),
        },
        "raw_timings": timing_records,
        "resource_samples": resource_samples,
        "scheduler_lateness_raw_ns": lateness_samples,
    }


def main():
    parser = argparse.ArgumentParser(description="RQ4 Pilot Calibration Benchmark (Attempt 002)")
    parser.add_argument("--device", default="Danmini_Doorbell", help="Governed device profile")
    parser.add_argument("--duration", type=float, default=10.0, help="Measurement duration per rate (s)")
    parser.add_argument("--repetitions", type=int, default=5, help="Repetitions per rate")
    parser.add_argument("--queue-capacity", type=int, default=1000, help="Bounded queue size")
    parser.add_argument("--output-dir", type=str, default="research/results/rq4/pilot/HN-AISS-R4-PILOT-20260818-001/attempt_002")
    args = parser.parse_args()

    out_dir = Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    thread_env = enforce_single_thread_controls()
    logger.info("Thread environment: %s", thread_env)

    # Load artifacts and workload
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device(args.device, ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)

    workload_path = Path("research/workloads/rq1-resource/workload_raw_Danmini_Doorbell.npz")
    workload_npz = np.load(workload_path)
    workload_features = workload_npz["features"]
    logger.info("Loaded workload: %d rows from %s", len(workload_features), workload_path)

    # Corrected candidate rates for Attempt 002
    candidate_rates = [1.0, 20.0, 40.0, 50.0, 60.0, 70.0, 80.0, 100.0, 200.0]

    # Permuted schedules across 5 repetitions to prevent systematic thermal bias
    perm_schedules = [
        [1.0, 20.0, 40.0, 50.0, 60.0, 70.0, 80.0, 100.0, 200.0],
        [200.0, 100.0, 80.0, 70.0, 60.0, 50.0, 40.0, 20.0, 1.0],
        [50.0, 70.0, 20.0, 100.0, 1.0, 80.0, 40.0, 200.0, 60.0],
        [80.0, 40.0, 200.0, 1.0, 60.0, 20.0, 100.0, 50.0, 70.0],
        [60.0, 200.0, 50.0, 80.0, 20.0, 70.0, 1.0, 40.0, 100.0],
    ]

    all_results: list[dict[str, Any]] = []
    raw_timing_dict: dict[str, Any] = {}
    accounting_validation: list[dict[str, Any]] = []

    logger.info("Beginning RQ4 Pilot Calibration (Attempt 002) across %d repetitions...", args.repetitions)

    for rep in range(args.repetitions):
        schedule = perm_schedules[rep % len(perm_schedules)]
        logger.info("=== Repetition %d / %d Schedule: %s ===", rep + 1, args.repetitions, schedule)
        for rate in schedule:
            logger.info("Testing rate %.1f rec/s for %.1fs (Measurement) + Full Drain...", rate, args.duration)
            res = run_single_condition_attempt002(
                evaluator=evaluator,
                workload_features=workload_features,
                target_rate=rate,
                duration_s=args.duration,
                queue_capacity=args.queue_capacity,
                warmup_n=100,
            )

            # Extract raw arrays
            timings = res.pop("raw_timings")
            res_samples = res.pop("resource_samples")
            lateness_raw = res.pop("scheduler_lateness_raw_ns")

            res_record = {
                "repetition": rep + 1,
                "target_rate": rate,
                **res,
            }
            all_results.append(res_record)

            key_prefix = f"rep_{rep + 1}_rate_{int(rate)}"
            raw_timing_dict[f"{key_prefix}_seq"] = np.array([r["seq"] for r in timings], dtype=np.int64)
            raw_timing_dict[f"{key_prefix}_phase"] = np.array([1 if r["phase"] == "MEASUREMENT" else 2 for r in timings], dtype=np.int8)
            raw_timing_dict[f"{key_prefix}_enqueue_ns"] = np.array([r["enqueue_ns"] for r in timings], dtype=np.int64)
            raw_timing_dict[f"{key_prefix}_start_ns"] = np.array([r["start_ns"] for r in timings], dtype=np.int64)
            raw_timing_dict[f"{key_prefix}_end_ns"] = np.array([r["end_ns"] for r in timings], dtype=np.int64)
            raw_timing_dict[f"{key_prefix}_scheduler_lateness_ns"] = lateness_raw

            accounting_validation.append({
                "repetition": rep + 1,
                "target_rate": rate,
                "status": res["accounting_status"],
                "accounting": res["accounting"],
                "errors": res["accounting_errors"],
            })

            logger.info(
                "Completed rate %.1f: Offered=%.1f, MeasCompletionRate=%.1f, DropRate=%.2f%%, SvcMedian=%.2fms, EndQueue=%d, DrainDuration=%.2fs, Status=%s",
                rate,
                res["rates"]["actual_offered_rate"],
                res["rates"]["measurement_completion_rate"],
                res["rates"]["measurement_drop_rate"] * 100,
                res["service_latency_ms"]["median"],
                res["accounting"]["queue_depth_at_measurement_end"],
                res["drain_duration_s"],
                res["accounting_status"],
            )

    # Save raw timing arrays NPZ
    npz_path = out_dir / "raw_latency_samples.npz"
    np.savez_compressed(npz_path, **raw_timing_dict)
    logger.info("Saved raw timing arrays to %s", npz_path)

    # Save summary metrics JSON
    summary_path = out_dir / "summary_metrics.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    logger.info("Saved summary metrics to %s", summary_path)

    # Save accounting validation JSON
    acc_path = out_dir / "accounting_validation.json"
    with open(acc_path, "w", encoding="utf-8") as f:
        json.dump(accounting_validation, f, indent=2)
    logger.info("Saved accounting validation to %s", acc_path)

    # Save pilot configuration & environment manifest
    config_path = out_dir / "pilot_config.json"
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump({
            "experiment_id": "HN-AISS-R4-PILOT-20260818-001",
            "attempt": "attempt_002",
            "role": "PILOT_ONLY",
            "device": args.device,
            "candidate_rates": candidate_rates,
            "measurement_duration_seconds": args.duration,
            "repetitions": args.repetitions,
            "queue_capacity": args.queue_capacity,
            "generator_isolation": "MULTIPROCESSING_PRODUCER",
            "thread_environment": thread_env,
        }, f, indent=2)

    # Generate SHA256 manifest
    sha_manifest = {}
    for p in out_dir.iterdir():
        if p.is_file() and p.name != "sha256_manifest.json":
            sha_manifest[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    with open(out_dir / "sha256_manifest.json", "w", encoding="utf-8") as f:
        json.dump(sha_manifest, f, indent=2)

    logger.info("RQ4 Pilot Calibration (Attempt 002) completed successfully. Artifacts in %s", out_dir)


if __name__ == "__main__":
    main()
