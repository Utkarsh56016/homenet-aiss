"""Rootless TEST_ONLY B3 receipt and recovery tests."""

from copy import deepcopy
from dataclasses import asdict, replace
import fcntl
import sqlite3

import pytest

from homenet_aiss.lab_live.b1_contract import Binding, Frame, Receipt, SCHEMA, WINDOW_NS, digest
from homenet_aiss.lab_live.b1_windows import FEATURE_SHA256, aggregate
from homenet_aiss.lab_live.b3_shadow import DIRECTION, MAX_AGE_NS, MODE, TEST_ONLY, WINDOW_KEY, ShadowLedger


SOURCE_BINDING = Binding("source", "topology", "02:00:00:00:00:01", "192.0.2.1", 0, 2 * WINDOW_NS)


def hexhash(character):
    return character * 64


@pytest.fixture
def windows():
    src = SOURCE_BINDING
    dst = Binding("dest", "topology", "02:00:00:00:00:02", "192.0.2.2", 0, 2 * WINDOW_NS)
    receipt = Receipt("PCAP_REPLAY", "test-run", "stream", "segment", hexhash("a"), hexhash("b"),
                      "topology", 0, 2 * WINDOW_NS, 0, 0, "PCAP_RECORD", 1, 1, 65535,
                      0, 0, 0, True, True, hexhash("c"))
    frame = Frame("PCAP_REPLAY", "test-run", "stream", "segment", 0, 1, "PCAP_RECORD", 1,
                  1, 65535, 48, 48, False, src.mac, dst.mac, src.ip, dst.ip, 1, 100)
    rows = aggregate([frame], receipt, [src, dst])
    return {
        "eligible": next(row for row in rows if row["device_id"] == "source" and row["status"] == "ELIGIBLE"),
        "empty": next(row for row in rows if row["device_id"] == "source" and row["status"] == "EMPTY"),
        "unqualified": next(row for row in aggregate([frame], replace(receipt, queue_drops=None), [src, dst])
                            if row["device_id"] == "source"),
    }


class Candidate:
    def __init__(self, value):
        self.value = value
        self.calls = 0
        self.manifest = {
            "schema": "B2_TEST_CANDIDATE_V1", "purpose": TEST_ONLY, "feature_schema": SCHEMA,
            "device_id": "source", "feature_contract_sha256": FEATURE_SHA256, "score_direction": DIRECTION,
            "binding_sha256": digest(asdict(SOURCE_BINDING)),
            "algorithm": "test-only-stub", "train_manifest_sha256": hexhash("e"),
            "learned_state_sha256": hexhash("f"), "code_sha256": hexhash("6"),
        }
        self.model_sha256 = digest(self.manifest)

    def score(self, features):
        self.calls += 1
        assert features == (1.0, 1.0, 48.0)
        if isinstance(self.value, Exception):
            raise self.value
        return self.value


class Calibration:
    def __init__(self, candidate, threshold=2.0):
        self.threshold = threshold
        self.manifest = {
            "schema": "B2_TEST_CALIBRATION_V1", "purpose": TEST_ONLY,
            "model_sha256": candidate.model_sha256, "threshold": threshold, "comparator": ">",
            "score_direction": DIRECTION, "calibration_manifest_sha256": hexhash("7"),
            "quantile": 0.95, "method": "higher",
        }
        self.threshold_sha256 = digest(self.manifest)


def test_disabled_and_live_refusal(tmp_path, windows):
    target = tmp_path / "shadow"
    ledger = ShadowLedger(target)
    with pytest.raises(PermissionError, match="TEST_ONLY"):
        ledger.record(windows["eligible"], now_ns=WINDOW_NS)
    with pytest.raises(ValueError, match="operational sources"):
        ledger.record({**windows["eligible"], "source_kind": "LIVE_CAPTURE_EVENT"},
                      now_ns=WINDOW_NS, purpose=TEST_ONLY)
    assert not target.exists()


@pytest.mark.parametrize(("score", "expected"), [(2.0, False), (2.5, True), (1.0, False)])
def test_comparator_and_restart_idempotency(tmp_path, windows, score, expected):
    path = tmp_path / "shadow"
    candidate = Candidate(score)
    calibration = Calibration(candidate)
    opts = {"purpose": TEST_ONLY, "candidate": candidate, "calibration": calibration}
    row = windows["eligible"]
    first = ShadowLedger(path).record(row, now_ns=WINDOW_NS, **opts)
    assert first["mode"] == MODE and first["purpose"] == TEST_ONLY and first["status"] == "SCORED"
    assert first["is_anomaly"] is expected
    assert first["provenance"]["source_sha256"] == hexhash("a")
    assert first["model_sha256"] == candidate.model_sha256
    assert first["threshold_sha256"] == calibration.threshold_sha256
    assert ShadowLedger(path).record(row, now_ns=WINDOW_NS + MAX_AGE_NS + 1, **opts) == first
    assert candidate.calls == 1

    conflicting = deepcopy(row)
    conflicting["provenance"]["source_sha256"] = hexhash("0")
    with pytest.raises(ValueError, match="conflicting B1 provenance"):
        ShadowLedger(path).record(conflicting, now_ns=WINDOW_NS, **opts)


@pytest.mark.parametrize(("kind", "advance", "reason"), [
    ("empty", WINDOW_NS, "WINDOW_EMPTY"), ("unqualified", 0, "WINDOW_INELIGIBLE"),
    ("eligible", -1, "WINDOW_NOT_CLOSED"), ("eligible", MAX_AGE_NS + 1, "STALE_WINDOW"),
    ("eligible", 0, "MODEL_UNAVAILABLE"),
])
def test_abstentions(tmp_path, windows, kind, advance, reason):
    row = windows[kind]
    out = ShadowLedger(tmp_path / "quality").record(row, now_ns=WINDOW_NS + advance, purpose=TEST_ONLY)
    assert out["status"] == "ABSTAINED" and out["reason"] == reason and out["mode"] == MODE
    assert out["score"] is None and out["is_anomaly"] is None


@pytest.mark.parametrize("score", [RuntimeError("write not attempted"), float("nan"), float("inf"), -1.0, True])
def test_scorer_failure_isolated(tmp_path, windows, score):
    candidate = Candidate(score)
    result = ShadowLedger(tmp_path / "shadow").record(
        windows["eligible"], now_ns=WINDOW_NS, purpose=TEST_ONLY, candidate=candidate,
        calibration=Calibration(candidate))
    assert result["status"] == "ABSTAINED" and result["reason"] == "TEST_SCORER_FAILED"
    assert result["score"] is None


@pytest.mark.parametrize("invalidate", ["hash", "binding", "rebound", "eligible", "calibration", "schema"])
def test_malformed_provenance_and_features_fail_closed(tmp_path, windows, invalidate):
    target = tmp_path / "shadow"
    candidate = Candidate(2.0)
    calibration = Calibration(candidate)
    row = deepcopy(windows["eligible"])
    if invalidate == "hash":
        candidate.model_sha256 = None
    elif invalidate == "binding":
        row["binding_sha256"] = hexhash("7")
    elif invalidate == "rebound":
        row["binding_sha256"] = row["provenance"]["binding_sha256"] = hexhash("7")
        row["window_id"] = digest({name: row[name] for name in WINDOW_KEY})
    elif invalidate == "eligible":
        row["features"][1] = 0.5
    elif invalidate == "calibration":
        calibration.manifest["comparator"] = ">="
    else:
        row["schema"] = "LAB_WINDOW_V2"
    with pytest.raises(ValueError):
        ShadowLedger(target).record(row, now_ns=WINDOW_NS, purpose=TEST_ONLY, candidate=candidate,
                                    calibration=calibration)
    assert not target.exists() and candidate.calls == 0


def test_capacity_lock_and_foreign_database_refusal(tmp_path, windows):
    ledger = ShadowLedger(tmp_path / "shadow", row_limit=1)
    ledger.record(windows["eligible"], now_ns=WINDOW_NS, purpose=TEST_ONLY)
    with pytest.raises(OverflowError, match="retention"):
        ledger.record(windows["empty"], now_ns=WINDOW_NS, purpose=TEST_ONLY)
    with (ledger.directory / "shadow.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(BlockingIOError):
            ledger.record(windows["eligible"], now_ns=WINDOW_NS, purpose=TEST_ONLY)

    foreign = tmp_path / "foreign"
    foreign.mkdir(mode=0o700)
    database = foreign / "shadow.sqlite3"
    with sqlite3.connect(database) as conn:
        conn.execute("CREATE TABLE frozen_demo (id INTEGER)")
    original = database.read_bytes()
    with pytest.raises(ValueError, match="not a B3"):
        ShadowLedger(foreign).record(windows["eligible"], now_ns=WINDOW_NS, purpose=TEST_ONLY)
    assert database.read_bytes() == original


def test_actual_b2_test_candidate_to_b3_receipt(tmp_path, windows):
    from homenet_aiss.lab_live.b2_candidate import TestDataset, TestWindow, calibrate, fit_candidate

    rows = []
    for index, count in enumerate(range(1, 17)):
        role = "TRAIN" if index < 6 else "CALIBRATION"
        rows.append(TestWindow(role, "source", "run-" + role, "block-" + role, "segment-" + role,
                               digest(["capture", role]), digest(["parent", role]),
                               tuple(digest([index, ordinal]) for ordinal in range(count)),
                               index * WINDOW_NS, "BENIGN", (float(count), .5, 48.0),
                               digest(asdict(SOURCE_BINDING))))
    dataset = TestDataset(tuple(rows))
    candidate = fit_candidate("COUNT_MAD", dataset, device_id="source", purpose=TEST_ONLY)
    calibration = calibrate(candidate, dataset, purpose=TEST_ONLY)
    result = ShadowLedger(tmp_path / "pipeline").record(windows["eligible"], now_ns=WINDOW_NS,
                                                       purpose=TEST_ONLY, candidate=candidate,
                                                       calibration=calibration)
    assert result["status"] == "SCORED"
    assert result["score"] == pytest.approx(abs(1 - 3.5) / 1.5)
    assert result["is_anomaly"] is False
    assert result["model_sha256"] == candidate.model_sha256


def test_corrupted_shadow_receipt_refused(tmp_path, windows):
    ledger = ShadowLedger(tmp_path / "shadow")
    original = ledger.record(windows["eligible"], now_ns=WINDOW_NS, purpose=TEST_ONLY)
    assert original["status"] == "ABSTAINED"
    with sqlite3.connect(ledger.directory / "shadow.sqlite3") as conn:
        conn.execute("UPDATE receipts SET body=replace(body, 'MODEL_UNAVAILABLE', 'UNVERIFIED')")
    with pytest.raises(ValueError, match="integrity"):
        ledger.record(windows["eligible"], now_ns=WINDOW_NS, purpose=TEST_ONLY)


def test_orphan_journal_refused_before_creating_database(tmp_path, windows):
    spool = tmp_path / "shadow"
    spool.mkdir(mode=0o700)
    journal = spool / "shadow.sqlite3-journal"
    journal.write_bytes(b"orphan")
    with pytest.raises(ValueError, match="orphan"):
        ShadowLedger(spool).record(windows["eligible"], now_ns=WINDOW_NS, purpose=TEST_ONLY)
    assert journal.read_bytes() == b"orphan"
    assert not (spool / "shadow.sqlite3").exists()
