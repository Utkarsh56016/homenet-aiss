"""Bounded derived feature and checkpoint storage for B1 replay."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import time

from homenet_aiss.lab_live.b1_contract import Receipt, SCHEMA, WINDOW_NS, canonical_bytes, digest
from homenet_aiss.lab_live.b1_windows import FEATURE_NAMES, FEATURE_SHA256, MAX_BINDINGS, MAX_SEGMENT_BINS, vector_sha256

APPLICATION_ID = 0x484E4231
PAGE_SIZE = 4096
DEFAULT_QUOTA = 128 * 1024 * 1024
MAX_ROWS = MAX_BINDINGS * MAX_SEGMENT_BINS
MAX_ROW_BYTES = 64 * 1024
MAX_TRANSACTION_BYTES = 4 * 1024 * 1024

WINDOW_KEY_FIELDS = ("schema", "config_sha256", "source_kind", "run_id", "stream_id", "segment_id",
                     "device_id", "binding_sha256", "window_start_ns")


def implementation_sha256() -> str:
    modules = ("b1_contract", "b1_replay", "b1_windows", "b1_store", "b1_cli")
    directory = Path(__file__).parent
    return digest({name: sha256((directory / f"{name}.py").read_bytes()).hexdigest() for name in modules})


def _record_payloads(receipt: Receipt, records: tuple[dict, ...]) -> list[tuple[str, bytes]]:
    if not isinstance(records, tuple) or not 1 <= len(records) <= MAX_ROWS:
        raise ValueError("invalid derived result count")
    receipt_hash = digest(asdict(receipt))
    payloads = []
    total_bytes = 0
    ids: set[str] = set()
    for row in records:
        try:
            key = {field: row[field] for field in WINDOW_KEY_FIELDS}
            identity = tuple(row[field] for field in ("source_kind", "run_id", "stream_id", "segment_id"))
            provenance = row["provenance"]
            window_id, status, features, vector = (
                row["window_id"], row["status"], row["features"], row["vector_sha256"]
            )
            start, end = row["window_start_ns"], row["window_end_ns"]
            if (
                identity != receipt.identity
                or row["schema"] != SCHEMA or row["config_sha256"] != receipt.config_sha256
                or provenance["config_sha256"] != receipt.config_sha256
                or provenance["capture_receipt_sha256"] != receipt_hash
                or provenance["source_sha256"] != receipt.source_sha256
                or provenance["coverage_evidence_sha256"] != receipt.evidence_sha256
                or provenance["binding_sha256"] != row["binding_sha256"]
                or provenance["feature_schema_sha256"] != FEATURE_SHA256
                or row["feature_names"] != list(FEATURE_NAMES)
                or window_id != digest(key) or window_id in ids
                or type(start) is not int or type(end) is not int or start % WINDOW_NS or end - start != WINDOW_NS
                or status not in ("ELIGIBLE", "EMPTY", "INELIGIBLE")
            ):
                raise ValueError("derived row identity or provenance mismatch")
            if status in ("ELIGIBLE", "EMPTY") and (
                not receipt.qualified or not receipt.coverage_start_ns <= start < end <= receipt.coverage_end_ns
            ):
                raise ValueError("derived row exceeds attested coverage")
            if status == "ELIGIBLE":
                count, sent, size = (row["packet_count"], row["egress_count"], row["captured_frame_bytes"])
                if (
                    any(type(value) is not int for value in (count, sent, size))
                    or not 1 <= count <= 4096 or not 0 <= sent <= count or not 42 * count <= size <= 65549 * count
                    or features != [float(count), sent / count, size / count]
                    or vector != vector_sha256(features) or row["reason"] != []
                ):
                    raise ValueError("eligible row has invalid feature data")
            elif features is not None or vector is not None:
                raise ValueError("unscorable row carries a feature vector")
            data = canonical_bytes(row)
        except (KeyError, TypeError, AttributeError) as exc:
            raise ValueError("malformed derived row") from exc
        total_bytes += len(data)
        if len(data) > MAX_ROW_BYTES or total_bytes > MAX_TRANSACTION_BYTES:
            raise ValueError("derived transaction exceeds byte limit")
        ids.add(window_id)
        payloads.append((window_id, data))
    return sorted(payloads)


class FeatureStore:
    """Use a private dedicated directory and one atomic commit per segment.

    DELETE journaling and a conservative one-quarter database allocation
    leave room for before-image pages and journal overhead. Independently
    enforce a total-file budget before admitting any write transaction.
    """

    def __init__(self, directory: Path, *, quota_bytes: int = DEFAULT_QUOTA, max_segments: int = 256):
        if (type(quota_bytes) is not int or not 16 * PAGE_SIZE <= quota_bytes <= DEFAULT_QUOTA
                or type(max_segments) is not int or not 1 <= max_segments <= 256):
            raise ValueError("invalid store bounds")
        self.directory = Path(directory).absolute()
        if self.directory.resolve() != self.directory:
            raise ValueError("derived store path must be canonical")
        self.directory.mkdir(mode=0o700, exist_ok=True)
        info = self.directory.stat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError("derived store directory must be private and owned")
        self.path = self.directory / "features.sqlite3"
        self.quota_bytes = quota_bytes
        self.max_segments = max_segments
        with self._connect() as db:
            app_id = db.execute("PRAGMA application_id").fetchone()[0]
            object_count = db.execute("SELECT count(*) FROM sqlite_schema").fetchone()[0]
            if app_id != APPLICATION_ID and (app_id or object_count):
                raise ValueError("not a B1 derived database")
            if not app_id:
                db.execute("BEGIN IMMEDIATE")
                db.execute(f"PRAGMA application_id = {APPLICATION_ID}")
                db.execute("CREATE TABLE config (quota_bytes INTEGER NOT NULL, max_segments INTEGER NOT NULL)")
                db.execute("INSERT INTO config VALUES (?,?)", (quota_bytes, max_segments))
                db.execute(
                    "CREATE TABLE segments (stream TEXT NOT NULL, ordinal INTEGER NOT NULL, "
                    "segment_id TEXT NOT NULL, source_sha TEXT NOT NULL UNIQUE, previous_sha TEXT, "
                    "receipt BLOB NOT NULL, code_commit TEXT NOT NULL, implementation_sha TEXT NOT NULL, "
                    "bindings_sha TEXT NOT NULL, "
                    "result_sha TEXT NOT NULL, gap_ns INTEGER, "
                    "PRIMARY KEY(stream, ordinal), UNIQUE(stream, segment_id))"
                )
                db.execute(
                    "CREATE TABLE windows (id TEXT PRIMARY KEY, stream TEXT NOT NULL, ordinal INTEGER NOT NULL, "
                    "body BLOB NOT NULL, body_sha TEXT NOT NULL, "
                    "FOREIGN KEY(stream, ordinal) REFERENCES segments(stream, ordinal))"
                )
                db.commit()
            self._check_config(db)

    def _check_config(self, db: sqlite3.Connection) -> None:
        if (db.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID
                or db.execute("SELECT * FROM config").fetchall() != [(self.quota_bytes, self.max_segments)]):
            raise ValueError("derived store configuration mismatch")

    def _check_files(self) -> None:
        if self.directory.resolve() != self.directory:
            raise ValueError("derived store directory changed identity")
        allowed = {"features.sqlite3", "features.sqlite3-journal", "store.lock"}
        size = 0
        for path in self.directory.iterdir():
            info = path.lstat()
            if (path.name not in allowed or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                    or info.st_uid != os.getuid() or info.st_mode & 0o022):
                raise ValueError("unexpected or unsafe file in derived store")
            size += info.st_size
        if size > self.quota_bytes:
            raise ValueError("derived store disk quota exhausted")

    @contextmanager
    def _connect(self):
        lock = self.directory / "store.lock"
        self._check_files()
        with os.fdopen(os.open(lock, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600), "rb") as stream:
            deadline = time.monotonic() + 5
            while True:
                try:
                    fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError as error:
                    if time.monotonic() >= deadline:
                        raise ValueError("derived store writer lock unavailable") from error
                    time.sleep(.02)
            self._check_files()
            if self.path.exists() and self.path.stat().st_size:
                with self.path.open("rb") as source:
                    header = source.read(100)
                if (len(header) != 100 or not header.startswith(b"SQLite format 3\x00")
                        or int.from_bytes(header[68:72], "big") != APPLICATION_ID):
                    raise ValueError("foreign or corrupt database in derived store")
            elif (self.directory / "features.sqlite3-journal").exists():
                raise ValueError("unexpected rollback journal without a B1 database")
            db = sqlite3.connect(self.path, timeout=5)
            try:
                if db.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                    raise ValueError("unexpected derived store journal mode")
                db.execute(f"PRAGMA page_size = {PAGE_SIZE}")
                if db.execute("PRAGMA page_size").fetchone()[0] != PAGE_SIZE:
                    raise ValueError("unexpected derived store page size")
                max_pages = self.quota_bytes // (4 * PAGE_SIZE)
                if db.execute(f"PRAGMA max_page_count = {max_pages}").fetchone()[0] != max_pages:
                    raise ValueError("derived store exceeds database allocation")
                db.execute("PRAGMA synchronous = FULL")
                db.execute("PRAGMA foreign_keys = ON")
                yield db
            except sqlite3.Error as error:
                if getattr(error, "sqlite_errorcode", None) == sqlite3.SQLITE_FULL:
                    raise ValueError("derived store disk quota exhausted") from error
                raise
            finally:
                db.close()

    def commit(self, receipt: Receipt, records: tuple[dict, ...], *, segment_index: int,
               previous_sha256: str | None, code_commit: str) -> bool:
        if (not isinstance(receipt, Receipt) or receipt.source_kind != "PCAP_REPLAY"
                or type(segment_index) is not int or not 0 <= segment_index <= 256
                or not isinstance(code_commit, str) or re.fullmatch(r"[0-9a-f]{40}", code_commit) is None
                or (previous_sha256 is not None and (
                    not isinstance(previous_sha256, str) or re.fullmatch(r"[0-9a-f]{64}", previous_sha256) is None
                ))):
            raise ValueError("invalid replay source or checkpoint metadata")

        windows = _record_payloads(receipt, records)
        bindings: dict[str, str] = {}
        for row in records:
            device, binding = row["device_id"], row["binding_sha256"]
            if (not isinstance(device, str) or not isinstance(binding, str)
                    or not re.fullmatch(r"[0-9a-f]{64}", binding)
                    or bindings.setdefault(device, binding) != binding):
                raise ValueError("inconsistent derived binding identity")
        if not 2 <= len(bindings) <= MAX_BINDINGS:
            raise ValueError("invalid derived binding count")
        stream = digest(receipt.identity[:3])
        result_sha = digest([data.decode() for _, data in windows])
        implementation_hash = implementation_sha256()
        binding_hash = digest(bindings)
        expected = (receipt.segment_id, receipt.source_sha256, previous_sha256,
                    canonical_bytes(asdict(receipt)), code_commit, implementation_hash, binding_hash, result_sha)
        with self._connect() as db:
            self._check_config(db)
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute(
                "SELECT segment_id, source_sha, previous_sha, receipt, code_commit, implementation_sha, bindings_sha, result_sha "
                "FROM segments WHERE stream=? AND ordinal=?", (stream, segment_index),
            ).fetchone()
            if prior is not None:
                if prior != expected:
                    raise ValueError("conflicting checkpoint replay")
                db.rollback()
                return False
            tip = db.execute("SELECT ordinal, source_sha, receipt, code_commit, implementation_sha, bindings_sha FROM segments "
                             "WHERE stream=? ORDER BY ordinal DESC LIMIT 1",
                             (stream,)).fetchone()
            if (segment_index, previous_sha256) != ((tip[0] + 1, tip[1]) if tip else (0, None)):
                raise ValueError("missing or conflicting predecessor checkpoint")
            if db.execute("SELECT count(*) FROM segments").fetchone()[0] >= self.max_segments:
                raise ValueError("derived store retention exhausted")
            if db.execute("SELECT 1 FROM segments WHERE source_sha=? OR (stream=? AND segment_id=?)",
                          (receipt.source_sha256, stream, receipt.segment_id)).fetchone():
                raise ValueError("conflicting source digest or segment identity")
            gap = None
            if tip is not None:
                previous = Receipt(**json.loads(tip[2]))
                if (previous.config_sha256, previous.topology_id, tip[3], tip[4], tip[5]) != (
                    receipt.config_sha256, receipt.topology_id, code_commit, implementation_hash, binding_hash
                ):
                    raise ValueError("capture provenance changed within stream")
                if previous.coverage_end_ns is None or receipt.coverage_start_ns is None:
                    raise ValueError("missing stream coverage boundary")
                gap = receipt.coverage_start_ns - previous.coverage_end_ns
                if gap < 0:
                    raise ValueError("overlapping or reversed stream coverage")
            db.execute("INSERT INTO segments VALUES (?,?,?,?,?,?,?,?,?,?,?)", (stream, segment_index, *expected, gap))
            self._write_windows(db, stream, segment_index, windows)
            self._check_files()
            db.commit()
        return True

    @staticmethod
    def _write_windows(db, stream, segment_index, windows) -> None:
        db.executemany("INSERT INTO windows VALUES (?,?,?,?,?)",
                       ((window_id, stream, segment_index, data, sha256(data).hexdigest())
                        for window_id, data in windows))

    def read_windows(self, *, limit: int = 128, offset: int = 0) -> tuple[dict, ...]:
        if (type(limit) is not int or not 1 <= limit <= 128 or type(offset) is not int
                or not 0 <= offset <= self.max_segments * MAX_ROWS):
            raise ValueError("invalid derived result page")
        with self._connect() as db:
            self._check_config(db)
            rows = db.execute(
                "SELECT body, body_sha FROM windows ORDER BY stream, ordinal, id LIMIT ? OFFSET ?", (limit, offset)
            )
            results = []
            for body, checksum in rows:
                if not isinstance(body, bytes) or len(body) > MAX_ROW_BYTES or sha256(body).hexdigest() != checksum:
                    raise ValueError("derived window integrity mismatch")
                results.append(json.loads(body))
            return tuple(results)
