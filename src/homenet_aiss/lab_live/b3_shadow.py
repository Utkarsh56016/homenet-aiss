"""Bounded TEST_ONLY score receipt sink with no operational source connection."""

from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
import fcntl
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import stat
from typing import Protocol

from homenet_aiss.lab_live.b1_contract import MAX_TIME_NS, SCHEMA, WINDOW_NS, canonical_bytes, digest
from homenet_aiss.lab_live.b1_windows import FEATURE_NAMES, FEATURE_SHA256, vector_sha256

MODE = "SHADOW_NO_ACTION"
TEST_ONLY = "TEST_ONLY"
MAX_AGE_NS = 70_000_000_000
MAX_ROWS = 4096
PAGE_SIZE = 4096
PAGE_LIMIT = 2048
APP_ID = 0x42485331
WINDOW_KEY = ("schema", "config_sha256", "source_kind", "run_id", "stream_id", "segment_id",
              "device_id", "binding_sha256", "window_start_ns")
LINEAGE = ("source_sha256", "capture_receipt_sha256", "coverage_evidence_sha256", "config_sha256",
           "binding_sha256", "feature_schema_sha256", "ordered_packets_sha256")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
HASH = re.compile(r"[0-9a-f]{64}")
DIRECTION = "HIGHER_IS_MORE_ANOMALOUS"


class CandidateScorer(Protocol):
    @property
    def manifest(self) -> dict: ...
    @property
    def model_sha256(self) -> str: ...
    def score(self, features: tuple[float, ...]) -> float: ...


class ScoreCalibration(Protocol):
    @property
    def manifest(self) -> dict: ...
    @property
    def threshold_sha256(self) -> str: ...
    @property
    def threshold(self) -> float: ...


def _sha(value: object) -> bool:
    return type(value) is str and HASH.fullmatch(value) is not None


def _ns(value: object) -> bool:
    return type(value) is int and 0 <= value <= MAX_TIME_NS


def _finite(value: object) -> bool:
    return type(value) in (int, float) and -(2**53) <= value <= 2**53 and math.isfinite(value)


@dataclass(frozen=True, slots=True)
class ShadowWindow:
    window_id: str
    device_id: str
    start_ns: int
    end_ns: int
    binding_sha256: str
    vector_sha256: str | None
    features: tuple[float, ...] | None
    status: str
    reasons: tuple[str, ...]
    window_sha256: str
    provenance: tuple[tuple[str, str | None], ...]

    @classmethod
    def from_b1(cls, row: dict) -> ShadowWindow:
        """Validate an immutable replay window before use in the test-only stage."""
        if type(row) is not dict or row.get("source_kind") != "PCAP_REPLAY":
            raise ValueError("operational sources unavailable; a B1 replay window is required")
        try:
            key = {name: row[name] for name in WINDOW_KEY}
            lineage = row["provenance"]
            start, end = row["window_start_ns"], row["window_end_ns"]
            status, reasons, features = row["status"], row["reason"], row["features"]
            vector_hash = row["vector_sha256"]
            packet_count = row["packet_count"]
            egress_count = row["egress_count"]
            frame_bytes = row["captured_frame_bytes"]
            ordinals = lineage["packet_ordinals"]
        except (KeyError, TypeError) as error:
            raise ValueError("incomplete B1 window") from error
        if (row.get("schema") != SCHEMA or row.get("feature_names") != list(FEATURE_NAMES)
                or not _ns(start) or not _ns(end) or start % WINDOW_NS != 0 or end - start != WINDOW_NS
                or any(type(key[name]) is not str or not IDENTIFIER.fullmatch(key[name])
                       for name in ("run_id", "stream_id", "segment_id", "device_id"))
                or type(lineage) is not dict or not _sha(row.get("window_id")) or row["window_id"] != digest(key)
                or any(not _sha(lineage.get(name)) for name in LINEAGE if name != "coverage_evidence_sha256")
                or lineage.get("coverage_evidence_sha256") is not None
                and not _sha(lineage["coverage_evidence_sha256"])
                or lineage["feature_schema_sha256"] != FEATURE_SHA256
                or key["binding_sha256"] != lineage["binding_sha256"]
                or key["config_sha256"] != lineage["config_sha256"]):
            raise ValueError("invalid B1 window identity or provenance")
        if (status not in ("ELIGIBLE", "INELIGIBLE", "EMPTY") or type(reasons) is not list or len(reasons) > 32
                or any(type(reason) is not str or not IDENTIFIER.fullmatch(reason) for reason in reasons)
                or (status == "INELIGIBLE") != bool(reasons)):
            raise ValueError("invalid B1 window eligibility")
        if (type(packet_count) is not int or not 0 <= packet_count <= 4096
                or type(egress_count) is not int or not 0 <= egress_count <= packet_count
                or type(frame_bytes) is not int or not packet_count * 42 <= frame_bytes <= packet_count * 65549
                or type(ordinals) is not list or len(ordinals) != packet_count
                or any(not _ns(ordinal) for ordinal in ordinals) or len(set(ordinals)) != packet_count
                or status == "EMPTY" and packet_count != 0):
            raise ValueError("invalid B1 packet membership or counts")
        if status == "ELIGIBLE":
            if (not packet_count or type(features) is not list or len(features) != len(FEATURE_NAMES)
                    or any(not _finite(value) for value in features)
                    or features != [packet_count, egress_count / packet_count, frame_bytes / packet_count]
                    or vector_hash != vector_sha256(features)
                    or not _sha(lineage.get("coverage_evidence_sha256"))):
                raise ValueError("invalid eligible B1 feature vector")
        elif features is not None or vector_hash is not None:
            raise ValueError("excluded B1 window carries a vector")
        source = tuple((name, lineage.get(name)) for name in LINEAGE)
        window_hash = digest({"key": key, "end_ns": end, "status": status, "reason": reasons,
                              "vector_sha256": vector_hash, "packet_count": packet_count,
                              "egress_count": egress_count, "captured_frame_bytes": frame_bytes,
                              "packet_ordinals": ordinals, "provenance": dict(source)})
        return cls(row["window_id"], key["device_id"], start, end, key["binding_sha256"],
                   vector_hash, tuple(features) if features is not None else None, status, tuple(reasons),
                   window_hash, source)


def _bounded_manifest(manifest: object, *, nested: bool = True) -> bool:
    if type(manifest) is not dict or len(manifest) > 16:
        return False
    for name, value in manifest.items():
        if type(name) is not str or not IDENTIFIER.fullmatch(name):
            return False
        if value is None or _finite(value) or type(value) is str and len(value) <= 256:
            continue
        if not nested or not _bounded_manifest(value, nested=False):
            return False
    return True


def _model_proof(window: ShadowWindow, candidate: CandidateScorer | None,
                 calibration: ScoreCalibration | None) -> dict:
    if candidate is None or calibration is None:
        if candidate is not None or calibration is not None:
            raise ValueError("candidate and calibration must be supplied together")
        return {}
    model, threshold = candidate.manifest, calibration.manifest
    if (not _bounded_manifest(model) or not _bounded_manifest(threshold)
            or not _sha(candidate.model_sha256) or not _sha(calibration.threshold_sha256)
            or model.get("schema") != "B2_TEST_CANDIDATE_V1" or model.get("purpose") != TEST_ONLY
            or model.get("feature_schema") != SCHEMA or model.get("feature_contract_sha256") != FEATURE_SHA256
            or model.get("device_id") != window.device_id
            or model.get("binding_sha256") != window.binding_sha256
            or not _sha(model.get("train_manifest_sha256")) or not _sha(model.get("learned_state_sha256"))
            or not _sha(model.get("code_sha256"))
            or model.get("score_direction") != DIRECTION
            or threshold.get("schema") != "B2_TEST_CALIBRATION_V1" or threshold.get("purpose") != TEST_ONLY
            or threshold.get("score_direction") != DIRECTION or threshold.get("comparator") != ">"
            or threshold.get("quantile") != 0.95 or threshold.get("method") != "higher"
            or threshold.get("model_sha256") != candidate.model_sha256
            or not _sha(threshold.get("calibration_manifest_sha256"))
            or not _finite(calibration.threshold) or calibration.threshold < 0
            or threshold.get("threshold") != calibration.threshold
            or digest(model) != candidate.model_sha256 or digest(threshold) != calibration.threshold_sha256):
        raise ValueError("invalid test-only candidate or calibration provenance")
    return {"model_sha256": candidate.model_sha256, "threshold_sha256": calibration.threshold_sha256,
            "training_manifest_sha256": model["train_manifest_sha256"], "model_code_sha256": model["code_sha256"],
            "calibration_manifest_sha256": threshold["calibration_manifest_sha256"],
            "score_direction": DIRECTION, "comparator": ">", "threshold": calibration.threshold}


class ShadowLedger:
    """A private, separate SQLite receipt sink capped at 8 MiB plus one rollback journal."""

    def __init__(self, directory: Path, *, row_limit: int = MAX_ROWS) -> None:
        self.directory = Path(directory)
        if type(row_limit) is not int or not 1 <= row_limit <= MAX_ROWS:
            raise ValueError("invalid shadow receipt capacity")
        self.row_limit = row_limit

    def record(self, row: dict, *, now_ns: int, purpose: str | None = None,
               candidate: CandidateScorer | None = None, calibration: ScoreCalibration | None = None) -> dict:
        """Persist a TEST_ONLY score or abstention once, with no path to network control."""
        if purpose != TEST_ONLY:
            raise PermissionError("shadow sandbox is disabled unless explicitly TEST_ONLY")
        if not _ns(now_ns):
            raise ValueError("invalid evaluator time")
        window = ShadowWindow.from_b1(row)
        proof = _model_proof(window, candidate, calibration)
        scope = digest([window.window_id, proof.get("model_sha256"), proof.get("threshold_sha256")])
        expected = digest([scope, window.binding_sha256, window.vector_sha256])
        root = self.directory
        if root.resolve() != root.absolute():
            raise ValueError("shadow ledger directory must not traverse a symlink")
        root.mkdir(mode=0o700, exist_ok=True)
        if (root.stat().st_mode & 0o077 or root.stat().st_uid != os.getuid()
                or any(path.name not in {"shadow.lock", "shadow.sqlite3", "shadow.sqlite3-journal"}
                       for path in root.iterdir())):
            raise ValueError("shadow ledger requires a dedicated private directory")
        lock_fd = os.open(root / "shadow.lock", os.O_NOFOLLOW | os.O_RDONLY | os.O_CREAT | os.O_NONBLOCK, 0o600)
        with os.fdopen(lock_fd, "rb") as lock:
            info = os.fstat(lock.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid()
                    or info.st_mode & 0o077 or info.st_size):
                raise ValueError("invalid shadow ledger lock")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return self._persist(expected, scope, window, now_ns, proof, candidate)

    def _persist(self, expected: str, scope: str, window: ShadowWindow, now_ns: int, proof: dict,
                 candidate: CandidateScorer | None) -> dict:
        path = self.directory / "shadow.sqlite3"
        journal = path.with_name("shadow.sqlite3-journal")
        if os.path.lexists(journal) and not os.path.lexists(path):
            raise ValueError("orphan shadow rollback journal requires review")
        for sibling in (path, journal):
            if not os.path.lexists(sibling):
                continue
            info = sibling.lstat()
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid()
                    or info.st_size > 2 * PAGE_SIZE * PAGE_LIMIT):
                raise ValueError("invalid shadow ledger file")
        if path.exists():
            with path.open("rb") as stream:
                header = stream.read(100)
            if header and (len(header) != 100 or header[:16] != b"SQLite format 3\x00"
                           or int.from_bytes(header[68:72], "big") != APP_ID):
                raise ValueError("path is not a B3 shadow ledger")
        with closing(sqlite3.connect(path, timeout=2)) as conn, conn:
            conn.execute("PRAGMA page_size=4096")
            if conn.execute("PRAGMA journal_mode=DELETE").fetchone()[0] != "delete":
                raise ValueError("shadow ledger requires bounded rollback-journal mode")
            conn.execute("PRAGMA synchronous=FULL")
            conn.execute("PRAGMA cache_spill=OFF")
            if (conn.execute("PRAGMA page_size").fetchone()[0] != PAGE_SIZE
                    or conn.execute(f"PRAGMA max_page_count={PAGE_LIMIT}").fetchone()[0] != PAGE_LIMIT):
                raise ValueError("shadow ledger page budget unavailable")
            conn.execute("BEGIN IMMEDIATE")
            conn.execute(f"PRAGMA application_id={APP_ID}")
            conn.execute("CREATE TABLE IF NOT EXISTS receipts (scope TEXT PRIMARY KEY, body TEXT NOT NULL, "
                         "body_sha256 TEXT NOT NULL)")
            existing = conn.execute("SELECT body, body_sha256 FROM receipts WHERE scope=?", (scope,)).fetchone()
            if existing:
                if sha256(existing[0].encode("utf-8")).hexdigest() != existing[1]:
                    raise ValueError("stored shadow receipt integrity mismatch")
                result = json.loads(existing[0])
                if result["receipt_id"] != expected or result["window_sha256"] != window.window_sha256:
                    raise ValueError("conflicting B1 provenance for existing shadow receipt")
                return result
            if conn.execute("SELECT COUNT(*) FROM receipts").fetchone()[0] >= self.row_limit:
                raise OverflowError("shadow receipt retention exhausted")
            result = {"schema": "B3_TEST_SHADOW_RECEIPT_V1", "purpose": TEST_ONLY, "mode": MODE,
                      "source_kind": "PCAP_REPLAY", "status": "ABSTAINED", "reason": None,
                      "receipt_id": expected, "window_id": window.window_id,
                      "window_sha256": window.window_sha256, "vector_sha256": window.vector_sha256,
                      "shadow_code_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                      "device_id": window.device_id, "window_start_ns": window.start_ns,
                      "window_end_ns": window.end_ns, "evaluated_at_ns": now_ns,
                      "window_status": window.status, "window_reasons": list(window.reasons),
                      "provenance": dict(window.provenance), "score": None, "is_anomaly": None, **proof}
            if window.status != "ELIGIBLE":
                result["reason"] = "WINDOW_" + window.status
            elif now_ns < window.end_ns:
                result["reason"] = "WINDOW_NOT_CLOSED"
            elif now_ns - window.end_ns > MAX_AGE_NS:
                result["reason"] = "STALE_WINDOW"
            elif candidate is None:
                result["reason"] = "MODEL_UNAVAILABLE"
            else:
                try:
                    score = candidate.score(window.features)
                    if not _finite(score) or score < 0:
                        raise ValueError("invalid score")
                    result.update(status="SCORED", score=score, is_anomaly=score > proof["threshold"])
                except Exception:
                    result["reason"] = "TEST_SCORER_FAILED"
            encoded = canonical_bytes(result)
            if len(encoded) > 8192:
                raise ValueError("shadow receipt exceeds evidence budget")
            conn.execute("INSERT INTO receipts VALUES (?,?,?)",
                         (scope, encoded.decode("utf-8"), sha256(encoded).hexdigest()))
            return result
