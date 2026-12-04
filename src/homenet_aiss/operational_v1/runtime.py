"""Supervised, bounded rootless operational runtime."""

from __future__ import annotations

from enum import Enum
import queue
import threading
from typing import Any

from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.operational_v1.pipeline import OperationalDecision, OperationalPipeline
from homenet_aiss.operational_v1.metrics import OperationalMetrics


class RuntimeState(str, Enum):
    STOPPED = "STOPPED"
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    STOPPING = "STOPPING"
    FAILED = "FAILED"
    RECOVERING = "RECOVERING"


class OperationalRuntime:
    """Queue-backed lifecycle wrapper; it never opens sockets or dispatches actions."""

    def __init__(self, pipeline: OperationalPipeline, *, queue_size: int = 1024,
                 metrics: OperationalMetrics | None = None) -> None:
        if queue_size < 1:
            raise ValueError("queue_size must be positive")
        self.pipeline = pipeline
        self.metrics = metrics or pipeline.metrics
        self.queue_size = queue_size
        self._queue: queue.Queue[PacketMetadata | None] = queue.Queue(maxsize=queue_size)
        self._thread: threading.Thread | None = None
        self._lock = threading.RLock()
        self._state = RuntimeState.STOPPED
        self._error: str | None = None
        self._decisions: list[OperationalDecision] = []
        self.submitted_packets = 0
        self.dropped_packets = 0
        self.processed_packets = 0

    @property
    def state(self) -> RuntimeState:
        with self._lock:
            return self._state

    def readiness(self) -> dict[str, Any]:
        return {
            "state": self.state.value,
            "model_ready": self.pipeline.detector.ready,
            "queue_capacity": self.queue_size,
            "queue_depth": self._queue.qsize(),
            "submitted_packets": self.submitted_packets,
            "processed_packets": self.processed_packets,
            "dropped_packets": self.dropped_packets,
            "last_error": self._error,
            "action_mode": "SIMULATED_OFFLINE",
            "enforcement_status": "NOT_AUTHORIZED",
            "action_executor": "SIMULATED_ACTION_GATEWAY",
            "watchdog_status": "NOT_AUTHORIZED",
            "metrics": self.metrics.snapshot(),
        }

    def start(self) -> None:
        with self._lock:
            if self._state == RuntimeState.RUNNING:
                return
            if self._state in {RuntimeState.STARTING, RuntimeState.STOPPING}:
                raise RuntimeError(f"runtime transition in progress: {self._state.value}")
            if not self.pipeline.detector.ready:
                self._state = RuntimeState.FAILED
                self._error = "MODEL_NOT_READY"
                raise RuntimeError("operational model must be fitted or loaded before start")
            self._state = RuntimeState.STARTING
            self._error = None
            self._queue = queue.Queue(maxsize=self.queue_size)
            self._thread = threading.Thread(target=self._worker, name="OperationalV1Runtime", daemon=True)
            self._thread.start()
            self._state = RuntimeState.RUNNING

    def submit(self, packet: PacketMetadata) -> bool:
        with self._lock:
            if self._state != RuntimeState.RUNNING:
                raise RuntimeError(f"cannot submit while runtime is {self._state.value}")
            self.submitted_packets += 1
            self.metrics.increment("submitted_packets")
        try:
            self._queue.put_nowait(packet)
            depth = self._queue.qsize()
            self.metrics.gauge("queue_depth", depth)
            self.metrics.gauge_max("queue_high_water", depth)
            return True
        except queue.Full:
            with self._lock:
                self.dropped_packets += 1
                self.metrics.increment("application_queue_drops")
            return False

    def stop(self, *, timeout: float = 5.0) -> list[OperationalDecision]:
        with self._lock:
            if self._state == RuntimeState.STOPPED:
                return list(self._decisions)
            if self._state != RuntimeState.RUNNING:
                raise RuntimeError(f"cannot stop while runtime is {self._state.value}")
            self._state = RuntimeState.STOPPING
        self._queue.put(None)
        if self._thread is not None:
            self._thread.join(timeout=timeout)
        if self._thread is not None and self._thread.is_alive():
            with self._lock:
                self._state = RuntimeState.FAILED
                self._error = "SHUTDOWN_DEADLINE_EXPIRED"
            raise TimeoutError("operational runtime did not stop before deadline")
        with self._lock:
            self._state = RuntimeState.STOPPED
            return list(self._decisions)

    def recover(self) -> None:
        with self._lock:
            if self._state != RuntimeState.FAILED:
                raise RuntimeError("recovery is only valid from FAILED")
            self._state = RuntimeState.RECOVERING
        self.start()

    def _worker(self) -> None:
        try:
            while True:
                packet = self._queue.get()
                try:
                    if packet is None:
                        self._decisions.extend(self.pipeline.flush())
                        return
                    self._decisions.extend(self.pipeline.ingest(packet))
                    self.processed_packets += 1
                    self.metrics.increment("processed_packets")
                    self.metrics.gauge("queue_depth", self._queue.qsize())
                    if packet.parse_status == "PARSE_ERROR":
                        self.metrics.increment("parse_errors")
                finally:
                    self._queue.task_done()
        except BaseException as exc:
            with self._lock:
                self._state = RuntimeState.FAILED
                self._error = f"{type(exc).__name__}: {exc}"
