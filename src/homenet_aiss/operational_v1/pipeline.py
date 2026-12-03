"""Rootless operational inference and simulated decision pipeline."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from typing import Any

from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.operational_v1.action_boundary import ActionGateway, ActionRequest
from homenet_aiss.operational_v1.contracts import OperationalFeatureVector, OperationalWindowExtractor
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.operational_v1.policy import OPERATIONAL_POLICY_VERSION, OperationalRiskPolicy


@dataclass(frozen=True)
class OperationalDecision:
    event_id: str
    record: dict[str, Any]


def _stable_id(vector: OperationalFeatureVector, model_version: str) -> str:
    raw = f"{vector.capture_session_id}|{vector.window_id}|{vector.digest()}|{model_version}"
    return "HN-AISS-OPS-" + hashlib.sha256(raw.encode()).hexdigest()[:24]


class OperationalPipeline:
    """Connect B5 metadata to operational features and a non-enforcing policy."""

    def __init__(
        self,
        *,
        extractor: OperationalWindowExtractor | None = None,
        detector: OperationalDetector | None = None,
        store: OperationalEventStore | None = None,
        action_gateway: ActionGateway | None = None,
        policy: OperationalRiskPolicy | None = None,
    ) -> None:
        self.extractor = extractor or OperationalWindowExtractor()
        self.detector = detector or OperationalDetector()
        self.store = store
        self.action_gateway = action_gateway or ActionGateway(store=store)
        self.policy = policy or OperationalRiskPolicy()

    def ingest(self, packet: PacketMetadata) -> list[OperationalDecision]:
        return self._evaluate(self.extractor.ingest(packet))

    def flush(self) -> list[OperationalDecision]:
        return self._evaluate(self.extractor.flush())

    def _evaluate(self, vectors: list[OperationalFeatureVector]) -> list[OperationalDecision]:
        decisions: list[OperationalDecision] = []
        for vector in vectors:
            if not vector.complete:
                continue
            score = self.detector.score(vector.features)
            risk = self.policy.evaluate(score=score.score, threshold=score.threshold)
            action = risk.action_proposed
            event_id = _stable_id(vector, score.model_version)
            action_id = "HN-AISS-ACTION-" + hashlib.sha256(f"{event_id}|{action}".encode()).hexdigest()[:24]
            requested_action = "BLOCK_CONTAIN" if action == "BLOCK_CONTAIN_PROPOSED" else "MONITOR"
            action_request = ActionRequest(
                action_id=action_id,
                event_id=event_id,
                device_identity=vector.device_binding,
                source_identity=vector.source_label,
                feature_window_id=vector.window_id,
                action=requested_action,
                execution_mode="SIMULATED_OFFLINE",
            )
            receipt = self.action_gateway.submit(action_request)
            now = datetime.now(timezone.utc).isoformat()
            receipt_id = "HN-AISS-OPS-RECEIPT-" + hashlib.sha256(event_id.encode()).hexdigest()[:20]
            record = {
                "event_id": event_id,
                "created_at_utc": now,
                "record_role": "LIVE_OPERATIONAL_V1_EVENT",
                "scientific_evidence_role": "ENGINEERING_DEMO_ONLY",
                "source_label": "LIVE_PACKET_OBSERVATION",
                "inference_mode": "LIVE_OPERATIONAL_V1",
                "qualification_status": "ENGINEERING_ONLY",
                "feature_vector": vector.as_dict(),
                "feature_digest_sha256": vector.digest(),
                "detector": {
                    "model_schema": score.model_schema,
                    "model_version": score.model_version,
                    "feature_schema": score.feature_schema,
                    "score": score.score,
                    "threshold": score.threshold,
                    "anomaly": score.anomaly,
                    "training_provenance": score.training_provenance,
                },
                "policy": {
                    "policy_version": OPERATIONAL_POLICY_VERSION,
                    "action_proposed": action,
                    "context_source": "OPERATOR_SUPPLIED_NOT_RESEARCH_CONTEXT",
                    "risk_context": {
                        "source": "OPERATOR_SUPPLIED_NOT_RESEARCH_CONTEXT",
                        "risk_level": risk.risk_level,
                        "score_interpretation": risk.score_interpretation,
                        "validated_for_action": risk.validated_for_action,
                    },
                },
                "action_request": asdict(action_request),
                "authorization_reference": action_request.authorization_reference,
                "action_id": action_id,
                "action_mode": "SIMULATED_OFFLINE",
                "enforcement_status": "NOT_AUTHORIZED",
                "action_receipt": {
                    "receipt_id": receipt_id,
                    **receipt.as_dict(),
                    "requested_action": action,
                    "mode": "SIMULATED_OFFLINE",
                    "message": "Operational proposal only; S8 enforcement is unavailable and was not called.",
                },
            }
            if self.store is not None:
                self.store.append(record)
            decisions.append(OperationalDecision(event_id=event_id, record=record))
        return decisions
