"""Supervised LIVE_OPERATIONAL_V1 process.

This process owns one bounded ``OperationalRuntime`` and, for an explicitly
authorized passive-live run, one ``LiveSniffer``.  It never starts the S8
worker and never performs network actions itself.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import sys
import threading
import time
import uuid

from homenet_aiss.ingestion.r3_authorization import (
    AuthorizationBundle,
    AuthorizationError,
    PostCreationIdentitySeal,
    PreCreationApproval,
)
from homenet_aiss.ingestion.sniffer import LiveSniffer, get_git_commit_sha, list_available_interfaces
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.contracts import OPERATIONAL_REPLAY_SOURCE_LABEL, OperationalWindowExtractor
from homenet_aiss.operational_v1.provisioning import ModelProvisioningError, verify_and_load_model
from homenet_aiss.operational_v1.runtime import OperationalRuntime, RuntimeState
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.operational_v1.metric_history import MetricHistoryStore


SERVICE_SCHEMA = "HOMENET_AISS_OPERATIONAL_SERVICE_V1"


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat()


class RuntimeStateFile:
    def __init__(self, runtime_dir: Path) -> None:
        self.runtime_dir = runtime_dir.resolve()
        self.runtime_dir.mkdir(parents=True, exist_ok=True)
        self.path = self.runtime_dir / "service-state.json"
        self.metrics_path = self.runtime_dir / "metrics.json"
        self.log_path = self.runtime_dir / "service.log"

    def log(self, message: str) -> None:
        with self.log_path.open("a", encoding="utf-8") as stream:
            stream.write(f"{_utc()} {message}\n")
            stream.flush()

    def write(self, *, state: str, mode: str, **fields: object) -> None:
        payload = {
            "schema": SERVICE_SCHEMA,
            "state": state,
            "mode": mode,
            "updated_at_utc": _utc(),
            "pid": os.getpid(),
            **fields,
        }
        tmp = self.path.with_name(f".{self.path.name}.{os.getpid()}.tmp")
        with tmp.open("w", encoding="utf-8") as stream:
            stream.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, self.path)
        directory = os.open(self.runtime_dir, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)

    def write_metrics(self, metrics: dict[str, object]) -> None:
        tmp = self.metrics_path.with_name(f".{self.metrics_path.name}.{os.getpid()}.tmp")
        with tmp.open("w", encoding="utf-8") as stream:
            stream.write(json.dumps(metrics, sort_keys=True, indent=2) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, self.metrics_path)
        directory = os.open(self.runtime_dir, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)


def _load_authorization(path: Path, current_commit: str) -> AuthorizationBundle:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        pre_data = dict(data["pre_creation"])
        pre_data["namespace_names"] = tuple(pre_data["namespace_names"])
        pre_data["veth_interfaces"] = tuple(pre_data["veth_interfaces"])
        pre_data["private_cidrs"] = tuple(pre_data["private_cidrs"])
        pre_data["allowed_commands"] = tuple(tuple(item) for item in pre_data["allowed_commands"])
        pre = PreCreationApproval(**pre_data)
        post = data.get("post_creation")
        seal = None
        if post is not None:
            post_data = dict(post)
            post_data["addresses"] = {k: tuple(v) for k, v in post_data["addresses"].items()}
            post_data["routes"] = {k: tuple(v) for k, v in post_data["routes"].items()}
            seal = PostCreationIdentitySeal(**post_data)
        bundle = AuthorizationBundle(pre_creation=pre, post_creation=seal)
        bundle.validate(current_commit=current_commit)
        return bundle
    except (OSError, KeyError, TypeError, ValueError, AuthorizationError) as exc:
        raise RuntimeError(f"authorization bundle rejected: {exc}") from exc


@dataclass(frozen=True)
class ServiceConfig:
    mode: str
    runtime_dir: Path
    db: Path
    model: Path
    manifest: Path | None
    interface: str | None
    bpf_filter: str | None
    authorization: Path | None
    duration: float | None
    queue_size: int


class OperationalService:
    def __init__(self, config: ServiceConfig) -> None:
        self.config = config
        self.state_file = RuntimeStateFile(config.runtime_dir)
        self.stop_event = threading.Event()
        self.sniffer: LiveSniffer | None = None
        self.runtime: OperationalRuntime | None = None
        self.runtime_id = f"runtime-{uuid.uuid4().hex}"
        self.metric_history = MetricHistoryStore(config.runtime_dir / "metrics_history.sqlite3")

    def _sample_metrics(self, *, mode: str, session_id: str | None = None) -> None:
        if self.runtime is None:
            return
        source = "OFFLINE_REPLAY" if mode == "operational-replay" else "ACTUAL_LIVE"
        self.metric_history.append_snapshot(
            self.runtime.readiness()["metrics"],
            runtime_id=self.runtime_id,
            source_provenance=source,
            session_id=session_id,
        )

    def _signal(self, signum: int, _frame: object) -> None:
        self.state_file.log(f"shutdown requested signal={signum}")
        self.stop_event.set()

    def run(self) -> int:
        cfg = self.config
        self.state_file.write(
            state=RuntimeState.STARTING.value,
            mode=cfg.mode,
            runtime_id=self.runtime_id,
            source_label="OFFLINE_REPLAY" if cfg.mode == "operational-replay" else "LIVE_PACKET_OBSERVATION",
            source_provenance="REPLAY" if cfg.mode == "operational-replay" else "ACTUAL_LIVE",
            capture_state="NOT_STARTED",
            model_status="LOADING",
            action_mode="SIMULATED_OFFLINE",
            enforcement_status="NOT_AUTHORIZED",
        )
        self.state_file.log(f"starting mode={cfg.mode}")
        try:
            if cfg.mode in {"passive-live", "authorized-lab"}:
                if not cfg.interface:
                    raise RuntimeError("an explicit capture interface is required")
                if cfg.interface not in list_available_interfaces():
                    raise RuntimeError(f"capture interface is unavailable: {cfg.interface}")
                if cfg.authorization is None:
                    raise RuntimeError("passive-live and authorized-lab require an authorization bundle")
                bundle = _load_authorization(cfg.authorization, get_git_commit_sha() or "")
                seal = bundle.post_creation
                if seal is None or cfg.interface != "ha-r0":
                    raise RuntimeError("capture interface is outside the sealed receiver scope")
                if cfg.bpf_filter != seal.bpf_filter:
                    raise RuntimeError("capture filter does not match the sealed authorization")
            verified = verify_and_load_model(cfg.model, manifest_path=cfg.manifest)
            store = OperationalEventStore(cfg.db)
            extractor = OperationalWindowExtractor(
                source_label=(OPERATIONAL_REPLAY_SOURCE_LABEL if cfg.mode == "operational-replay"
                              else "LIVE_PACKET_OBSERVATION")
            )
            pipeline = OperationalPipeline(detector=verified.detector, store=store, extractor=extractor)
            self.runtime = OperationalRuntime(pipeline, queue_size=cfg.queue_size)
            self.runtime.start()
            capture_state = "READY" if cfg.mode == "operational-replay" else "STARTING"
            self.state_file.write(
                state=RuntimeState.RUNNING.value,
                mode=cfg.mode,
                runtime_id=self.runtime_id,
                source_label="OFFLINE_REPLAY" if cfg.mode == "operational-replay" else "LIVE_PACKET_OBSERVATION",
                source_provenance="REPLAY" if cfg.mode == "operational-replay" else "ACTUAL_LIVE",
                capture_state=capture_state,
                model_status="READY",
                model_schema=verified.manifest["model_schema"],
                model_version=verified.manifest["model_version"],
                feature_schema=verified.manifest["feature_schema"],
                artifact_sha256=verified.artifact_sha256,
                capture_interface=cfg.interface,
                capture_filter=cfg.bpf_filter,
                action_mode="SIMULATED_OFFLINE",
                enforcement_status="NOT_AUTHORIZED",
            )
            if cfg.mode in {"passive-live", "authorized-lab"}:
                output = cfg.runtime_dir / "capture" / "capture.jsonl"
                self.sniffer = LiveSniffer(
                    interface=cfg.interface or "",
                    bpf_filter=cfg.bpf_filter,
                    output_log_path=output,
                    queue_size=cfg.queue_size,
                    duration_seconds=cfg.duration,
                    metadata_callback=self.runtime.submit,
                )
                self.sniffer.start()
                if not self.sniffer.wait_capture_ready(timeout=2.0):
                    raise RuntimeError("capture source readiness barrier did not complete")
                self.state_file.write(state=RuntimeState.RUNNING.value, mode=cfg.mode,
                                      runtime_id=self.runtime_id, source_label="LIVE_PACKET_OBSERVATION",
                                      source_provenance="ACTUAL_LIVE", capture_state="RUNNING",
                                      capture_session_id=self.sniffer.session_id,
                                      capture_timestamp_origin="B5_APPLICATION_OBSERVATION_UTC",
                                      capture_socket_ready=True,
                                      model_status="READY", action_mode="SIMULATED_OFFLINE",
                                      enforcement_status="NOT_AUTHORIZED")
            self.state_file.log("service ready")
            last_metrics_write = 0.0
            while not self.stop_event.is_set():
                if self.sniffer is not None and not self.sniffer.is_running:
                    break
                if self.runtime is not None and time.monotonic() - last_metrics_write >= 1.0:
                    readiness = self.runtime.readiness()
                    self.state_file.write_metrics(readiness["metrics"])
                    self._sample_metrics(mode=cfg.mode, session_id=self.sniffer.session_id if self.sniffer else None)
                    last_metrics_write = time.monotonic()
                time.sleep(0.2)
            self.state_file.write(state=RuntimeState.STOPPING.value, mode=cfg.mode,
                                  capture_state="STOPPING", model_status="READY",
                                  action_mode="SIMULATED_OFFLINE", enforcement_status="NOT_AUTHORIZED")
            if self.sniffer is not None:
                self.sniffer.stop()
            if self.runtime is not None:
                self.runtime.stop()
            readiness = self.runtime.readiness() if self.runtime is not None else {}
            if self.runtime is not None:
                self.state_file.write_metrics(readiness["metrics"])
                self._sample_metrics(mode=cfg.mode, session_id=self.sniffer.session_id if self.sniffer else None)
            capture = self.sniffer.session_record.model_dump() if self.sniffer is not None else None
            self.state_file.write(state=RuntimeState.STOPPED.value, mode=cfg.mode,
                                  runtime_id=self.runtime_id,
                                  source_label="OFFLINE_REPLAY" if cfg.mode == "operational-replay" else "LIVE_PACKET_OBSERVATION",
                                  capture_state="STOPPED", model_status="READY",
                                  runtime=readiness, capture=capture,
                                  action_mode="SIMULATED_OFFLINE", enforcement_status="NOT_AUTHORIZED")
            self.state_file.log("service stopped cleanly")
            return 0
        except BaseException as exc:
            self.state_file.log(f"service failed: {type(exc).__name__}: {exc}")
            self.state_file.write(state=RuntimeState.FAILED.value, mode=cfg.mode,
                                  capture_state="FAILED", model_status="FAILED",
                                  error=f"{type(exc).__name__}: {exc}",
                                  action_mode="SIMULATED_OFFLINE", enforcement_status="NOT_AUTHORIZED")
            try:
                if self.sniffer is not None:
                    self.sniffer.stop()
                if self.runtime is not None and self.runtime.state == RuntimeState.RUNNING:
                    self.runtime.stop()
            except BaseException as cleanup_exc:
                self.state_file.log(f"cleanup failed: {type(cleanup_exc).__name__}: {cleanup_exc}")
            return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("operational-replay", "passive-live", "authorized-lab"), required=True)
    parser.add_argument("--runtime-dir", type=Path, required=True)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--interface")
    parser.add_argument("--filter", dest="bpf_filter")
    parser.add_argument("--authorization", type=Path)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--queue-size", type=int, default=1024)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    service = OperationalService(ServiceConfig(
        mode=args.mode, runtime_dir=args.runtime_dir.resolve(), db=args.db.resolve(),
        model=args.model.resolve(), manifest=args.manifest.resolve() if args.manifest else None,
        interface=args.interface, bpf_filter=args.bpf_filter,
        authorization=args.authorization.resolve() if args.authorization else None,
        duration=args.duration, queue_size=args.queue_size,
    ))
    signal.signal(signal.SIGTERM, service._signal)
    signal.signal(signal.SIGINT, service._signal)
    return service.run()


if __name__ == "__main__":
    raise SystemExit(main())

