"""Offline TEST_ONLY contextual review proposals from B3 replay receipts."""

from __future__ import annotations

from contextlib import closing
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import sqlite3
import stat

from homenet_aiss.lab_live.b1_contract import MAX_TIME_NS, WINDOW_NS, canonical_bytes, digest
from homenet_aiss.lab_live.b1_windows import FEATURE_SHA256
from homenet_aiss.lab_live.b3_shadow import DIRECTION, HASH, IDENTIFIER, LINEAGE, MAX_AGE_NS, MODE, TEST_ONLY
from homenet_aiss.policies.evaluator import evaluate_p0, evaluate_p1

WINDOW_TTL_NS = 30_000_000_000
DEVICE_COOLDOWN_NS = 10_000_000_000
ROW_LIMIT = 1024
PAGE_SIZE = 4096
PAGE_LIMIT = 1024
APP_ID = 0x484E4330
MAX_INPUT_BYTES = 8192
DB_NAME = "c0-policy.sqlite3"
BASE_FIELDS = frozenset({
    "schema", "purpose", "mode", "source_kind", "status", "reason", "receipt_id", "window_id",
    "window_sha256", "vector_sha256", "shadow_code_sha256", "device_id", "window_start_ns",
    "window_end_ns", "evaluated_at_ns", "window_status", "window_reasons", "provenance",
    "score", "is_anomaly",
})
MODEL_HASHES = ("model_sha256", "threshold_sha256", "training_manifest_sha256",
                "model_code_sha256", "calibration_manifest_sha256")
PROOF_FIELDS = frozenset((*MODEL_HASHES, "score_direction", "comparator", "threshold"))


def _hash(value: object) -> bool:
    return type(value) is str and HASH.fullmatch(value) is not None


def _identifier(value: object) -> bool:
    return type(value) is str and IDENTIFIER.fullmatch(value) is not None


def _time(value: object) -> bool:
    return type(value) is int and 0 <= value <= MAX_TIME_NS


def _score(value: object) -> bool:
    return type(value) in (int, float) and 0 <= value <= 2**53 and math.isfinite(value)


@dataclass(frozen=True, slots=True)
class ApprovedContext:
    device_id: str
    binding_sha256: str
    model_sha256: str
    threshold_sha256: str
    vulnerability: int
    criticality: int

    def __post_init__(self) -> None:
        if (not _identifier(self.device_id)
                or any(not _hash(value) for value in (
                    self.binding_sha256, self.model_sha256, self.threshold_sha256))
                or any(type(value) is not int or not 0 <= value <= 3
                       for value in (self.vulnerability, self.criticality))):
            raise ValueError("invalid test-only context approval")


@dataclass(frozen=True, slots=True)
class CandidateReceipt:
    receipt_id: str
    window_id: str
    device_id: str
    source_sha256: str
    binding_sha256: str
    model_sha256: str | None
    threshold_sha256: str | None
    vector_sha256: str | None
    input_sha256: str
    window_end_ns: int
    evaluated_at_ns: int
    status: str
    anomaly: bool | None

    @classmethod
    def from_b3(cls, row: dict) -> CandidateReceipt:
        if type(row) is not dict or set(row) not in (BASE_FIELDS, BASE_FIELDS | PROOF_FIELDS):
            raise ValueError("invalid B3 receipt fields")
        if (row["schema"], row["purpose"], row["mode"], row["source_kind"]) != (
                "B3_TEST_SHADOW_RECEIPT_V1", TEST_ONLY, MODE, "PCAP_REPLAY"):
            raise ValueError("only TEST_ONLY B3 replay receipts are accepted")
        if (not _identifier(row["device_id"]) or any(not _hash(row[key]) for key in (
                "receipt_id", "window_id", "window_sha256", "shadow_code_sha256"))):
            raise ValueError("invalid B3 receipt identity")
        lineage = row["provenance"]
        if (type(lineage) is not dict or set(lineage) != set(LINEAGE)
                or any(not _hash(lineage[key]) for key in LINEAGE if key != "coverage_evidence_sha256")
                or (lineage["coverage_evidence_sha256"] is not None
                    and not _hash(lineage["coverage_evidence_sha256"]))
                or lineage["feature_schema_sha256"] != FEATURE_SHA256):
            raise ValueError("invalid B3 source lineage")

        start, end, evaluated = row["window_start_ns"], row["window_end_ns"], row["evaluated_at_ns"]
        if (not all(_time(value) for value in (start, end, evaluated))
                or start % WINDOW_NS or end - start != WINDOW_NS):
            raise ValueError("invalid B3 receipt time")
        wstate, reasons = row["window_status"], row["window_reasons"]
        vector = row["vector_sha256"]
        if (wstate not in ("ELIGIBLE", "INELIGIBLE", "EMPTY") or type(reasons) is not list
                or len(reasons) > 32 or any(not _identifier(reason) for reason in reasons)
                or (wstate == "INELIGIBLE") != bool(reasons)
                or (wstate == "ELIGIBLE" and (not _hash(vector) or not _hash(lineage["coverage_evidence_sha256"])))
                or (wstate != "ELIGIBLE" and vector is not None)):
            raise ValueError("invalid B3 window eligibility")

        proof = PROOF_FIELDS <= row.keys()
        model = row.get("model_sha256")
        threshold = row.get("threshold_sha256")
        if proof and (any(not _hash(row[key]) for key in MODEL_HASHES)
                      or row["score_direction"] != DIRECTION or row["comparator"] != ">"
                      or not _score(row["threshold"])):
            raise ValueError("invalid B3 model or threshold proof")

        if proof:
            # B3 carries the fields needed to reconstruct the canonical B2 calibration.
            calibration = {
                "schema": "B2_TEST_CALIBRATION_V1",
                "purpose": TEST_ONLY,
                "model_sha256": model,
                "calibration_manifest_sha256": row["calibration_manifest_sha256"],
                "quantile": 0.95,
                "method": "higher",
                "comparator": row["comparator"],
                "threshold": row["threshold"],
                "score_direction": row["score_direction"],
            }
            if threshold != digest(calibration):
                raise ValueError("B3 calibration digest does not match the receipt")

        score, anomaly = row["score"], row["is_anomaly"]
        status, reason = row["status"], row["reason"]
        if status == "SCORED":
            if (not proof or wstate != "ELIGIBLE" or reason is not None or not _score(score)
                    or type(anomaly) is not bool or anomaly != (score > row["threshold"])
                    or not end <= evaluated <= end + MAX_AGE_NS):
                raise ValueError("invalid B3 scored receipt")
        elif status == "ABSTAINED":
            if score is not None or anomaly is not None:
                raise ValueError("abstention carries a score")
            if wstate != "ELIGIBLE":
                expected_reason = "WINDOW_" + wstate
            elif evaluated < end:
                expected_reason = "WINDOW_NOT_CLOSED"
            elif evaluated > end + MAX_AGE_NS:
                expected_reason = "STALE_WINDOW"
            elif not proof:
                expected_reason = "MODEL_UNAVAILABLE"
            else:
                expected_reason = "TEST_SCORER_FAILED"
            if reason != expected_reason:
                raise ValueError("invalid B3 abstention reason")
        else:
            raise ValueError("invalid B3 receipt status")

        scope = digest([row["window_id"], model, threshold])
        if row["receipt_id"] != digest([scope, lineage["binding_sha256"], vector]):
            raise ValueError("B3 receipt identity conflicts with its lineage")
        encoded = canonical_bytes(row)
        if len(encoded) > MAX_INPUT_BYTES:
            raise ValueError("B3 receipt exceeds C0 input budget")
        return cls(row["receipt_id"], row["window_id"], row["device_id"], lineage["source_sha256"],
                   lineage["binding_sha256"], model, threshold, vector, sha256(encoded).hexdigest(),
                   end, evaluated, status, anomaly)


@dataclass(frozen=True, slots=True)
class Proposal:
    """Immutable advisory output. It carries no executor parameters."""

    status: str
    reason: str | None
    proposal_id: str | None = None
    receipt_id: str | None = None
    device_id: str | None = None
    issued_ns: int | None = None
    expires_ns: int | None = None
    source_sha256: str | None = None
    model_sha256: str | None = None
    threshold_sha256: str | None = None
    binding_sha256: str | None = None
    vector_sha256: str | None = None
    receipt_sha256: str | None = None
    context_sha256: str | None = None
    vulnerability: int | None = None
    criticality: int | None = None
    comparison_p0: str | None = None
    comparison_p1: str | None = None
    consensus: None = None
    confidence: None = None
    purpose: str = TEST_ONLY
    mode: str = MODE
    authorization: str = "NOT_AUTHORIZED"


class ProposalLedger:
    """Dedicated bounded transaction log. Only explicit TEST_ONLY receipt replay is supported."""

    def __init__(self, directory: Path) -> None:
        self.directory = Path(directory).absolute()

    def submit(self, row: dict | None, *, now_ns: int, context: ApprovedContext | None = None,
               purpose: str | None = None) -> Proposal:
        if purpose != TEST_ONLY:
            raise PermissionError("C0 proposals require explicit TEST_ONLY purpose")
        if not _time(now_ns):
            raise ValueError("invalid C0 evaluation time")
        if row is None:
            return Proposal("SUPPRESSED", "NO_SOURCE")
        event = CandidateReceipt.from_b3(row)
        result = Proposal(
            "SUPPRESSED", None, receipt_id=event.receipt_id, device_id=event.device_id,
            source_sha256=event.source_sha256, model_sha256=event.model_sha256,
            threshold_sha256=event.threshold_sha256, binding_sha256=event.binding_sha256,
            vector_sha256=event.vector_sha256, receipt_sha256=event.input_sha256,
        )
        if event.status == "ABSTAINED":
            return replace(result, reason="B3_ABSTAINED")
        if now_ns < event.evaluated_at_ns:
            return replace(result, reason="STALE_OR_FUTURE_SOURCE")
        approved = (event.device_id, event.binding_sha256, event.model_sha256, event.threshold_sha256)
        if context is None:
            return replace(result, reason="NO_APPROVED_CONTEXT")
        if type(context) is not ApprovedContext:
            raise ValueError("invalid C0 context")
        if approved != (context.device_id, context.binding_sha256, context.model_sha256, context.threshold_sha256):
            return replace(result, reason="CONTEXT_BINDING_MISMATCH")

        root = self.directory
        path = root / DB_NAME
        if now_ns >= event.window_end_ns + MAX_AGE_NS and not path.exists():
            return replace(result, reason="STALE_OR_FUTURE_SOURCE")
        if root.resolve() != root:
            raise ValueError("C0 ledger directory must not traverse a symlink")
        root.mkdir(mode=0o700, exist_ok=True)
        if root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
            raise ValueError("C0 ledger requires a dedicated private directory")
        journal = path.with_name(DB_NAME + "-journal")
        for entry in root.iterdir():
            info = entry.lstat()
            if (entry not in (path, journal) or not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                    or info.st_nlink != 1 or info.st_mode & 0o022 or info.st_size > 2 * PAGE_LIMIT * PAGE_SIZE):
                raise ValueError("invalid C0 ledger file")
        if journal.exists() and not path.exists():
            raise ValueError("orphan C0 journal requires review")
        if path.exists():
            with path.open("rb") as stream:
                header = stream.read(100)
            if (len(header) != 100 or header[:16] != b"SQLite format 3\x00"
                    or int.from_bytes(header[68:72], "big") != APP_ID):
                raise ValueError("path is not a C0 ledger")

        with closing(sqlite3.connect(path, timeout=2)) as conn, conn:
            if conn.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                raise ValueError("C0 requires rollback journaling")
            conn.execute(f"PRAGMA page_size={PAGE_SIZE}")
            conn.execute("PRAGMA synchronous=FULL")
            conn.execute("PRAGMA cache_spill=OFF")
            if (conn.execute("PRAGMA page_size").fetchone()[0] != PAGE_SIZE
                    or conn.execute(f"PRAGMA max_page_count={PAGE_LIMIT}").fetchone()[0] != PAGE_LIMIT):
                raise ValueError("C0 page budget unavailable")
            conn.execute("BEGIN IMMEDIATE")
            current_app = conn.execute("PRAGMA application_id").fetchone()[0]
            if current_app == 0 and conn.execute("SELECT COUNT(*) FROM sqlite_schema").fetchone()[0] == 0:
                conn.execute(f"PRAGMA application_id={APP_ID}")
                conn.execute(
                    "CREATE TABLE decisions (window_id TEXT PRIMARY KEY, input_sha TEXT NOT NULL, "
                    "device_id TEXT NOT NULL, seen_ns INTEGER NOT NULL, issued_ns INTEGER, "
                    "body BLOB NOT NULL, body_sha TEXT NOT NULL)"
                )
                conn.execute("CREATE TABLE clock (id INTEGER PRIMARY KEY CHECK (id=1), high_ns INTEGER NOT NULL)")
                conn.execute("INSERT INTO clock VALUES (1, 0)")
            elif current_app != APP_ID:
                raise ValueError("path is not a C0 ledger")
            return self._record(conn, event, context, result, now_ns)

    @staticmethod
    def _record(conn, event: CandidateReceipt, context: ApprovedContext, result: Proposal,
                now_ns: int) -> Proposal:
        context_hash = digest(asdict(context))
        inputs = digest([event.input_sha256, context_hash])
        existing = conn.execute(
            "SELECT input_sha, body, body_sha FROM decisions WHERE window_id=?", (event.window_id,)
        ).fetchone()
        entry = None
        if existing is not None:
            known, body, checksum = existing
            if inputs != known:
                raise ValueError("conflicting receipt or context for existing window")
            if type(body) is not bytes or len(body) > MAX_INPUT_BYTES or sha256(body).hexdigest() != checksum:
                raise ValueError("C0 stored decision integrity mismatch")
            entry = Proposal(**json.loads(body))
        clock = conn.execute("SELECT high_ns FROM clock WHERE id=1").fetchone()
        if clock is None or not _time(clock[0]):
            raise ValueError("C0 ledger clock integrity mismatch")
        if now_ns < clock[0]:
            return replace(result, reason="C0_CLOCK_REVERSED")
        if now_ns > clock[0]:
            conn.execute("UPDATE clock SET high_ns=? WHERE id=1", (now_ns,))
        if now_ns >= event.window_end_ns + MAX_AGE_NS:
            return replace(result, reason="STALE_OR_FUTURE_SOURCE")
        if entry is not None:
            if entry.issued_ns is not None and not entry.issued_ns <= now_ns < entry.expires_ns:
                return replace(result, reason="PROPOSAL_EXPIRED_OR_FUTURE")
            return entry

        count = conn.execute("SELECT COUNT(*) FROM decisions").fetchone()[0]
        if count >= ROW_LIMIT:
            raise OverflowError("C0 proposal ledger retention exhausted")
        last_issued = conn.execute(
            "SELECT MAX(issued_ns) FROM decisions WHERE device_id=?", (event.device_id,)
        ).fetchone()[0]
        if not event.anomaly:
            result = replace(result, reason="NO_ANOMALY")
        elif last_issued is not None and now_ns - last_issued < DEVICE_COOLDOWN_NS:
            result = replace(result, reason="DEVICE_COOLDOWN")
        else:
            expires = min(now_ns + WINDOW_TTL_NS, event.window_end_ns + MAX_AGE_NS, MAX_TIME_NS)
            if expires <= now_ns:
                return replace(result, reason="STALE_OR_FUTURE_SOURCE")
            result = replace(
                result, status="REVIEW_CONTEXT", proposal_id=digest(["C0_PROPOSAL_V1", inputs]),
                issued_ns=now_ns, expires_ns=expires, context_sha256=context_hash,
                vulnerability=context.vulnerability, criticality=context.criticality,
                comparison_p0=evaluate_p0(1).name,
                comparison_p1=evaluate_p1(1, context.vulnerability, context.criticality).name,
            )
        body = canonical_bytes(asdict(result))
        conn.execute("INSERT INTO decisions VALUES (?,?,?,?,?,?,?)",
                     (event.window_id, inputs, event.device_id, now_ns, result.issued_ns,
                      body, sha256(body).hexdigest()))
        return result
