#!/usr/bin/env python3
"""Governed RQ4 Systems Calibration Pilot Runner.

Characterizes throughput, latency distribution, queuing dynamics, resource consumption,
and input-record loss envelope for the integrated HomeNet-AiSS S4 decision pipeline.

Role: PILOT_ONLY (Calibration and Saturation Bracketing).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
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


class MonotonicScheduler:
    """Precise deadline-based offered-load producer with DROP_NEW queue overflow."""

    @staticmethod
    def run_producer(
        workload_features: np.ndarray,
        target_rate: float,
        duration_seconds: float,
        input_queue: queue.Queue,
        queue_capacity: int,
        stop_event: threading.Event,
        accounting: dict[str, int],
    ) -> None:
        """Dispatches records at target rate using deadline sleeping."""
        total_rows = len(workload_features)
        interval_ns = int(1e9 / target_rate)
        start_ns = time.perf_counter_ns()
        end_ns = start_ns + int(duration_seconds * 1e9)

        idx = 0
        seq = 0
        next_deadline_ns = start_ns

        while time.perf_counter_ns() < end_ns and not stop_event.is_set():
            # Busy-wait / sleep hybrid to exact deadline
            now = time.perf_counter_ns()
            sleep_remaining_s = (next_deadline_ns - now) / 1e9
            if sleep_remaining_s > 0.001:
                time.sleep(sleep_remaining_s - 0.0005)
            while time.perf_counter_ns() < next_deadline_ns:
                pass

            enqueue_time_ns = time.perf_counter_ns()
            row = workload_features[idx % total_rows]

            accounting["submitted"] += 1
            if input_queue.qsize() >= queue_capacity:
                accounting["dropped"] += 1
            else:
                input_queue.put((seq, enqueue_time_ns, row))
                accounting["accepted"] += 1

            seq += 1
            idx += 1
            next_deadline_ns += interval_ns


class LinuxResourceSampler(threading.Thread):
    """Samples process CPU% and RSS memory at regular intervals using /proc."""

    def __init__(self, interval_s: float = 0.1) -> None:
        super().__init__(daemon=True)
        self.interval_s = interval_s
        self.profiler = ResourceProfiler(device="cpu")
        self.stop_event = threading.Event()
        self.samples: list[dict[str, Any]] = []

    def run(self) -> None:
        # Prime initial telemetry
        _ = self.profiler.get_current_memory_telemetry()
        while not self.stop_event.is_set():
            time.sleep(self.interval_s)
            now_ns = time.perf_counter_ns()
            mem_data = self.profiler.get_current_memory_telemetry()
            self.samples.append({
                "timestamp_ns": now_ns,
                "cpu_percent": mem_data.get("process_cpu_percent") or 0.0,
                "rss_mb": mem_data.get("rss_mb") or 0.0,
            })

    def stop(self) -> list[dict[str, Any]]:
        self.stop_event.set()
        self.join(timeout=1.0)
        return self.samples


def run_single_condition(
    evaluator: S4PipelineEvaluator,
    workload_features: np.ndarray,
    target_rate: float,
    duration_s: float,
    queue_capacity: int = 1000,
    warmup_n: int = 100,
) -> dict[str, Any]:
    """Runs a single load-point benchmark repetition."""
    # 1. Warmup
    for i in range(warmup_n):
        evaluator.evaluate_single_record(workload_features[i % len(workload_features)])

    # 2. Setup queues and accounting
    input_queue = queue.Queue(maxsize=queue_capacity + 100)
    stop_event = threading.Event()
    accounting = {"submitted": 0, "accepted": 0, "dropped": 0, "processed": 0}
    timing_records: list[Tuple[int, int, int]] = []  # (enqueue_ns, start_ns, end_ns)
    max_observed_queue = 0

    # 3. Start Resource Sampler
    sampler = LinuxResourceSampler(interval_s=0.1)
    sampler.start()

    # 4. Worker function
    worker_stop = threading.Event()

    def worker_loop():
        nonlocal max_observed_queue
        while not worker_stop.is_set():
            try:
                qsize = input_queue.qsize()
                if qsize > max_observed_queue:
                    max_observed_queue = qsize
                item = input_queue.get(timeout=0.05)
            except queue.Empty:
                continue

            seq, t_enqueue, row = item
            t_start = time.perf_counter_ns()
            _ = evaluator.evaluate_single_record(row)
            t_end = time.perf_counter_ns()

            timing_records.append((t_enqueue, t_start, t_end))
            accounting["processed"] += 1
            input_queue.task_done()

    worker_thread = threading.Thread(target=worker_loop, daemon=True)
    worker_thread.start()

    # 5. Run Producer
    start_bench_ns = time.perf_counter_ns()
    MonotonicScheduler.run_producer(
        workload_features=workload_features,
        target_rate=target_rate,
        duration_seconds=duration_s,
        input_queue=input_queue,
        queue_capacity=queue_capacity,
        stop_event=stop_event,
        accounting=accounting,
    )
    stop_bench_ns = time.perf_counter_ns()

    # 6. Drain remaining accepted items in queue
    drain_timeout_s = 5.0
    drain_start = time.time()
    while not input_queue.empty() and (time.time() - drain_start < drain_timeout_s):
        time.sleep(0.01)

    worker_stop.set()
    worker_thread.join(timeout=2.0)
    resource_samples = sampler.stop()

    actual_duration_s = (stop_bench_ns - start_bench_ns) / 1e9

    # 7. Compute timing arrays
    if timing_records:
        t_arr = np.array(timing_records, dtype=np.int64)
        enqueue_arr = t_arr[:, 0]
        start_arr = t_arr[:, 1]
        end_arr = t_arr[:, 2]

        service_times_ns = end_arr - start_arr
        queue_wait_ns = start_arr - enqueue_arr
        total_times_ns = end_arr - enqueue_arr
    else:
        enqueue_arr = np.array([], dtype=np.int64)
        start_arr = np.array([], dtype=np.int64)
        end_arr = np.array([], dtype=np.int64)
        service_times_ns = np.array([], dtype=np.int64)
        queue_wait_ns = np.array([], dtype=np.int64)
        total_times_ns = np.array([], dtype=np.int64)

    # Invariants Verification
    assert accounting["submitted"] == accounting["accepted"] + accounting["dropped"], "Submitted accounting mismatch"
    assert accounting["processed"] <= accounting["accepted"], "Processed exceeds accepted"
    assert np.all(service_times_ns >= 0), "Negative service time detected"
    assert np.all(queue_wait_ns >= 0), "Negative queue wait detected"

    actual_offered_rate = accounting["submitted"] / actual_duration_s if actual_duration_s > 0 else 0
    completed_throughput = accounting["processed"] / actual_duration_s if actual_duration_s > 0 else 0
    drop_rate = accounting["dropped"] / accounting["submitted"] if accounting["submitted"] > 0 else 0

    cpu_vals = [s["cpu_percent"] for s in resource_samples if s["cpu_percent"] > 0] or [0.0]
    rss_vals = [s["rss_mb"] for s in resource_samples if s["rss_mb"] > 0] or [0.0]

    return {
        "target_rate": target_rate,
        "actual_offered_rate": actual_offered_rate,
        "completed_throughput": completed_throughput,
        "actual_duration_s": actual_duration_s,
        "accounting": accounting,
        "drop_rate": drop_rate,
        "max_observed_queue": max_observed_queue,
        "service_time_mean_ms": float(np.mean(service_times_ns) / 1e6) if len(service_times_ns) > 0 else 0,
        "service_time_median_ms": float(np.median(service_times_ns) / 1e6) if len(service_times_ns) > 0 else 0,
        "service_time_p95_ms": float(np.percentile(service_times_ns, 95) / 1e6) if len(service_times_ns) > 0 else 0,
        "service_time_p99_ms": float(np.percentile(service_times_ns, 99) / 1e6) if len(service_times_ns) > 0 else 0,
        "service_time_max_ms": float(np.max(service_times_ns) / 1e6) if len(service_times_ns) > 0 else 0,
        "queue_wait_mean_ms": float(np.mean(queue_wait_ns) / 1e6) if len(queue_wait_ns) > 0 else 0,
        "queue_wait_p95_ms": float(np.percentile(queue_wait_ns, 95) / 1e6) if len(queue_wait_ns) > 0 else 0,
        "queue_wait_p99_ms": float(np.percentile(queue_wait_ns, 99) / 1e6) if len(queue_wait_ns) > 0 else 0,
        "total_time_mean_ms": float(np.mean(total_times_ns) / 1e6) if len(total_times_ns) > 0 else 0,
        "total_time_p95_ms": float(np.percentile(total_times_ns, 95) / 1e6) if len(total_times_ns) > 0 else 0,
        "total_time_p99_ms": float(np.percentile(total_times_ns, 99) / 1e6) if len(total_times_ns) > 0 else 0,
        "cpu_percent_mean": float(np.mean(cpu_vals)),
        "cpu_percent_peak": float(np.max(cpu_vals)),
        "rss_mb_mean": float(np.mean(rss_vals)),
        "rss_mb_peak": float(np.max(rss_vals)),
        "raw_timings": {
            "enqueue_ns": enqueue_arr,
            "start_ns": start_arr,
            "end_ns": end_arr,
        },
        "resource_samples": resource_samples,
    }


def main():
    parser = argparse.ArgumentParser(description="RQ4 Pilot Calibration Benchmark")
    parser.add_argument("--device", default="Danmini_Doorbell", help="Governed device profile")
    parser.add_argument("--duration", type=float, default=10.0, help="Measurement duration per rate (s)")
    parser.add_argument("--repetitions", type=int, default=5, help="Repetitions per rate")
    parser.add_argument("--queue-capacity", type=int, default=1000, help="Bounded queue size")
    parser.add_argument("--output-dir", type=str, default="research/results/rq4/pilot/HN-AISS-R4-PILOT-20260818-001/attempt_001")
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

    # Initial candidate rates
    candidate_rates = [1.0, 50.0, 100.0, 200.0, 500.0, 1000.0]

    # Pre-defined permutation schedule to avoid systematic thermal bias
    perm_schedules = [
        [1.0, 50.0, 100.0, 200.0, 500.0, 1000.0],
        [1000.0, 500.0, 200.0, 100.0, 50.0, 1.0],
        [50.0, 200.0, 1000.0, 1.0, 100.0, 500.0],
        [500.0, 100.0, 1.0, 1000.0, 200.0, 50.0],
        [200.0, 1.0, 500.0, 50.0, 1000.0, 100.0],
    ]

    all_results: list[dict[str, Any]] = []
    raw_timing_dict: dict[str, Any] = {}

    logger.info("Beginning RQ4 Pilot Calibration across %d repetitions...", args.repetitions)

    for rep in range(args.repetitions):
        schedule = perm_schedules[rep % len(perm_schedules)]
        logger.info("=== Repetition %d / %d Schedule: %s ===", rep + 1, args.repetitions, schedule)
        for rate in schedule:
            logger.info("Testing rate %.1f rec/s for %.1fs...", rate, args.duration)
            res = run_single_condition(
                evaluator=evaluator,
                workload_features=workload_features,
                target_rate=rate,
                duration_s=args.duration,
                queue_capacity=args.queue_capacity,
                warmup_n=100,
            )

            # Store summary and extract raw timing arrays
            timings = res.pop("raw_timings")
            res_samples = res.pop("resource_samples")

            res_record = {
                "repetition": rep + 1,
                "target_rate": rate,
                **res,
            }
            all_results.append(res_record)

            key_prefix = f"rep_{rep + 1}_rate_{int(rate)}"
            raw_timing_dict[f"{key_prefix}_enqueue_ns"] = timings["enqueue_ns"]
            raw_timing_dict[f"{key_prefix}_start_ns"] = timings["start_ns"]
            raw_timing_dict[f"{key_prefix}_end_ns"] = timings["end_ns"]

            logger.info(
                "Completed rate %.1f rec/s: Offered=%.1f, Completed=%.1f, DropRate=%.2f%%, SvcMedian=%.2fms, SvcP99=%.2fms, PeakQueue=%d",
                rate,
                res["actual_offered_rate"],
                res["completed_throughput"],
                res["drop_rate"] * 100,
                res["service_time_median_ms"],
                res["service_time_p99_ms"],
                res["max_observed_queue"],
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

    # Save pilot configuration & environment manifest
    config_path = out_dir / "pilot_config.json"
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump({
            "experiment_id": "HN-AISS-R4-PILOT-20260818-001",
            "attempt": "attempt_001",
            "role": "PILOT_ONLY",
            "device": args.device,
            "candidate_rates": candidate_rates,
            "duration_seconds": args.duration,
            "repetitions": args.repetitions,
            "queue_capacity": args.queue_capacity,
            "thread_environment": thread_env,
        }, f, indent=2)

    # Generate SHA256 manifest
    sha_manifest = {}
    for p in out_dir.iterdir():
        if p.is_file() and p.name != "sha256_manifest.json":
            sha_manifest[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    with open(out_dir / "sha256_manifest.json", "w", encoding="utf-8") as f:
        json.dump(sha_manifest, f, indent=2)

    logger.info("RQ4 Pilot Calibration completed successfully. Artifacts in %s", out_dir)


if __name__ == "__main__":
    main()
