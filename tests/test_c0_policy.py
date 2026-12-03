"""Rootless C0 contracts, advisory output, and persistent replay checks."""

from copy import deepcopy
from dataclasses import FrozenInstanceError, asdict, replace
from itertools import product
import ast
import os
from pathlib import Path
import sqlite3

import pytest

from homenet_aiss.lab_live import c0_policy
from homenet_aiss.lab_live.b1_contract import WINDOW_NS, digest
from homenet_aiss.lab_live.b3_shadow import MAX_AGE_NS, ShadowLedger

from test_b3_shadow import Candidate, Calibration, windows
from homenet_aiss.lab_live.b3_shadow import WINDOW_KEY
from homenet_aiss.policies.evaluator import evaluate_p0, evaluate_p1

from homenet_aiss.lab_live.c0_policy import (
    ApprovedContext, CandidateReceipt, DEVICE_COOLDOWN_NS, ProposalLedger, TEST_ONLY, WINDOW_TTL_NS,
)


def score_receipt(path, window, *, score=5.0, start_ns=0, model_version=None):
    window = deepcopy(window)
    window["window_start_ns"] = start_ns
    window["window_end_ns"] = start_ns + WINDOW_NS
    window["window_id"] = digest({key: window[key] for key in WINDOW_KEY})
    candidate = Candidate(score)
    candidate.manifest.update(device_id=window["device_id"], binding_sha256=window["binding_sha256"])
    if model_version is not None:
        candidate.manifest["learned_state_sha256"] = digest(model_version)
    candidate.model_sha256 = digest(candidate.manifest)
    calibration = Calibration(candidate)
    receipt = ShadowLedger(path).record(window, now_ns=window["window_end_ns"], purpose=TEST_ONLY,
                                        candidate=candidate, calibration=calibration)
    context = ApprovedContext(window["device_id"], window["binding_sha256"],
                              candidate.model_sha256, calibration.threshold_sha256, 2, 1)
    return receipt, context


def propose(ledger, receipt, context, now):
    return ledger.submit(receipt, context=context, now_ns=now, purpose=TEST_ONLY)


def test_explicit_purpose_no_runtime_route_and_missing_source(tmp_path, windows):
    ledger = ProposalLedger(tmp_path / "c0")
    receipt, context = score_receipt(tmp_path / "b3", windows["eligible"])
    with pytest.raises(PermissionError, match="TEST_ONLY"):
        ledger.submit(receipt, now_ns=WINDOW_NS)
    assert propose(ledger, None, None, WINDOW_NS).reason == "NO_SOURCE"
    assert propose(ledger, receipt, None, WINDOW_NS).reason == "NO_APPROVED_CONTEXT"
    with pytest.raises(ValueError, match="only TEST_ONLY"):
        propose(ledger, dict(receipt, source_kind="LIVE_CAPTURE_EVENT"), context, WINDOW_NS)
    assert not ledger.directory.exists()
    tree = ast.parse(Path(c0_policy.__file__).read_text())
    suspicious = ("executor", "network_actions", "nft", "iptables", "subprocess", "socket", "service")
    assert not any(any(part in str(getattr(stmt, "module", ""))
                       or any(part in alias.name for alias in stmt.names) for part in suspicious)
                   for stmt in ast.walk(tree) if isinstance(stmt, (ast.Import, ast.ImportFrom)))


@pytest.mark.parametrize(("key", "value"), [
    ("receipt_id", "e"*64), ("mode", "LIVE"), ("status", "PENDING"), ("vector_sha256", None),
    ("threshold", float("inf")), ("score", float("nan")), ("is_anomaly", False),
    ("score_direction", "LOWER"), ("comparator", ">="), ("evaluated_at_ns", -1),
    ("window_reasons", ["WRONG"]), ("target", "unexpected network target"),
])
def test_malformed_receipt_never_creates_ledger(tmp_path, windows, key, value):
    receipt, context = score_receipt(tmp_path / "b3", windows["eligible"])
    ledger = ProposalLedger(tmp_path / "c0")
    with pytest.raises(ValueError):
        propose(ledger, {**receipt, key: value}, context, WINDOW_NS)
    assert not ledger.directory.exists()


@pytest.mark.parametrize("changed", [
    {"threshold": 6.0, "is_anomaly": False},
    {"threshold": 1.0},
    {"calibration_manifest_sha256": "0" * 64},
])
def test_calibration_manifest_must_match_approved_digest(tmp_path, windows, changed):
    receipt, context = score_receipt(tmp_path / "b3", windows["eligible"])
    ledger = ProposalLedger(tmp_path / "c0")
    with pytest.raises(ValueError, match="calibration digest"):
        propose(ledger, {**receipt, **changed}, context, WINDOW_NS)
    assert not ledger.directory.exists()


def test_strict_comparator_abstention_and_staleness(tmp_path, windows):
    ledger = ProposalLedger(tmp_path / "c0")
    receipt, context = score_receipt(tmp_path / "b3", windows["eligible"], score=2.0)
    assert propose(ledger, receipt, context, WINDOW_NS - 1).reason == "STALE_OR_FUTURE_SOURCE"
    assert propose(ledger, receipt, context, WINDOW_NS + MAX_AGE_NS).reason == "STALE_OR_FUTURE_SOURCE"
    assert not ledger.directory.exists()

    abstention = ShadowLedger(tmp_path / "b3").record(windows["eligible"], now_ns=WINDOW_NS,
                                                       purpose=TEST_ONLY)
    assert propose(ledger, abstention, context, WINDOW_NS).reason == "B3_ABSTAINED"
    assert not ledger.directory.exists()
    assert propose(ledger, receipt, context, WINDOW_NS).reason == "NO_ANOMALY"


def test_immutable_comparison_only_proposal_with_scope_and_ttl(tmp_path, windows):
    receipt, context = score_receipt(tmp_path / "b3", windows["eligible"])
    ledger = ProposalLedger(tmp_path / "c0")
    emitted = propose(ledger, receipt, context, WINDOW_NS)
    assert emitted.status == "REVIEW_CONTEXT"
    assert emitted.mode == "SHADOW_NO_ACTION" and emitted.authorization == "NOT_AUTHORIZED"
    assert emitted.consensus is None and emitted.confidence is None
    assert emitted.comparison_p0 == "BLOCK_CONTAIN" and emitted.comparison_p1 == "BLOCK_CONTAIN"
    assert not hasattr(emitted, "action") and not hasattr(emitted, "target")
    assert emitted.expires_ns == WINDOW_NS + WINDOW_TTL_NS
    assert emitted.source_sha256 == receipt["provenance"]["source_sha256"]
    assert emitted.vector_sha256 == receipt["vector_sha256"]
    assert emitted.model_sha256 == receipt["model_sha256"]
    assert emitted.context_sha256 == digest(asdict(context))
    assert emitted.receipt_sha256 == digest(receipt)
    with pytest.raises(FrozenInstanceError):
        emitted.expires_ns += 1
    restored = ProposalLedger(ledger.directory)
    assert propose(restored, receipt, context, emitted.expires_ns - 1) == emitted
    expired = propose(restored, receipt, context, emitted.expires_ns)
    assert expired.status == "SUPPRESSED" and expired.reason == "PROPOSAL_EXPIRED_OR_FUTURE"
    reversed_clock = propose(ProposalLedger(ledger.directory), receipt, context, emitted.expires_ns - 1)
    assert reversed_clock.reason == "C0_CLOCK_REVERSED" and reversed_clock.proposal_id is None


def test_stale_source_replay_advances_existing_ledger_clock(tmp_path, windows):
    receipt, context = score_receipt(tmp_path / "b3", windows["eligible"])
    sink = tmp_path / "c0"
    assert propose(ProposalLedger(sink), receipt, context, WINDOW_NS).status == "REVIEW_CONTEXT"
    assert propose(ProposalLedger(sink), receipt, context, WINDOW_NS + MAX_AGE_NS).reason == "STALE_OR_FUTURE_SOURCE"
    assert propose(ProposalLedger(sink), receipt, context, WINDOW_NS + 1).reason == "C0_CLOCK_REVERSED"


def test_binding_conflict_model_rebound_and_context_pin(tmp_path, windows):
    receipt, context = score_receipt(tmp_path / "b3", windows["eligible"])
    ledger = ProposalLedger(tmp_path / "c0")
    for field in ("binding_sha256", "model_sha256", "threshold_sha256"):
        assert propose(ledger, receipt, replace(context, **{field: "0"*64}), WINDOW_NS).reason == "CONTEXT_BINDING_MISMATCH"
    assert not ledger.directory.exists()
    assert propose(ledger, receipt, context, WINDOW_NS).status == "REVIEW_CONTEXT"
    conflicting = deepcopy(receipt)
    conflicting["provenance"]["source_sha256"] = "0"*64
    assert CandidateReceipt.from_b3(conflicting).receipt_id == receipt["receipt_id"]
    with pytest.raises(ValueError, match="conflicting"):
        propose(ledger, conflicting, context, WINDOW_NS)
    with pytest.raises(ValueError, match="conflicting"):
        propose(ledger, receipt, replace(context, criticality=0), WINDOW_NS)
    reissued, new_context = score_receipt(tmp_path / "b3", windows["eligible"], model_version="rebuilt")
    assert reissued["window_id"] == receipt["window_id"] and reissued["model_sha256"] != receipt["model_sha256"]
    with pytest.raises(ValueError, match="conflicting"):
        propose(ledger, reissued, new_context, WINDOW_NS)


def test_cooldown_persists_across_restart_and_does_not_extend(tmp_path, windows):
    first, context = score_receipt(tmp_path / "b3", windows["eligible"])
    second, _ = score_receipt(tmp_path / "b3", windows["eligible"], start_ns=WINDOW_NS)
    third, _ = score_receipt(tmp_path / "b3", windows["eligible"], start_ns=2 * WINDOW_NS)
    sink = tmp_path / "c0"
    assert propose(ProposalLedger(sink), first, context, WINDOW_NS).issued_ns == WINDOW_NS
    denied = propose(ProposalLedger(sink), second, context, 2 * WINDOW_NS)
    assert denied.reason == "DEVICE_COOLDOWN"
    assert propose(ProposalLedger(sink), second, context, 3 * WINDOW_NS) == denied
    granted = propose(ProposalLedger(sink), third, context, WINDOW_NS + DEVICE_COOLDOWN_NS)
    assert granted.status == "REVIEW_CONTEXT"
    assert granted.proposal_id != propose(ProposalLedger(sink), first, context, 3 * WINDOW_NS).proposal_id


def test_distinct_device_has_independent_cooldown(tmp_path, windows):
    first, context = score_receipt(tmp_path / "b3", windows["eligible"])
    peer = deepcopy(windows["eligible"])
    peer["device_id"] = "separate-device"
    peer["binding_sha256"] = peer["provenance"]["binding_sha256"] = digest("independent-fixture-binding")
    second, peer_context = score_receipt(tmp_path / "b3", peer)
    ledger = ProposalLedger(tmp_path / "c0")
    assert propose(ledger, first, context, WINDOW_NS).status == "REVIEW_CONTEXT"
    assert propose(ledger, second, peer_context, WINDOW_NS).status == "REVIEW_CONTEXT"


def test_context_comparisons_match_offline_baseline_for_every_allowed_context(tmp_path, windows):
    receipt, context = score_receipt(tmp_path / "b3", windows["eligible"])
    for vulnerability, criticality in product(range(4), repeat=2):
        ledger = ProposalLedger(tmp_path / f"c0-{vulnerability}-{criticality}")
        proposal = propose(ledger, receipt, replace(context, vulnerability=vulnerability,
                                                   criticality=criticality), WINDOW_NS)
        assert proposal.comparison_p0 == evaluate_p0(1).name
        assert proposal.comparison_p1 == evaluate_p1(1, vulnerability, criticality).name
        assert proposal.mode == "SHADOW_NO_ACTION" and proposal.authorization == "NOT_AUTHORIZED"


def test_capacity_corruption_and_foreign_db_fail_closed(tmp_path, windows, monkeypatch):
    first, context = score_receipt(tmp_path / "b3", windows["eligible"])
    second, _ = score_receipt(tmp_path / "b3", windows["eligible"], start_ns=WINDOW_NS)
    sink = tmp_path / "c0"
    monkeypatch.setattr(c0_policy, "ROW_LIMIT", 1)
    assert propose(ProposalLedger(sink), first, context, WINDOW_NS).issued_ns == WINDOW_NS
    with pytest.raises(OverflowError, match="retention"):
        propose(ProposalLedger(sink), second, context, 2 * WINDOW_NS)
    with sqlite3.connect(sink / c0_policy.DB_NAME) as conn:
        conn.execute("UPDATE decisions SET body_sha='corrupt'")
    with pytest.raises(ValueError, match="integrity"):
        propose(ProposalLedger(sink), first, context, WINDOW_NS)
    foreign = tmp_path / "foreign"
    foreign.mkdir(mode=0o700)
    with sqlite3.connect(foreign / c0_policy.DB_NAME) as conn:
        conn.execute("CREATE TABLE frozen_demo (id INTEGER)")
    original = (foreign / c0_policy.DB_NAME).read_bytes()
    with pytest.raises(ValueError, match="not a C0"):
        propose(ProposalLedger(foreign), first, context, WINDOW_NS)
    assert (foreign / c0_policy.DB_NAME).read_bytes() == original


def test_process_death_rolls_back_proposal_and_cooldown(tmp_path, windows, monkeypatch):
    first, context = score_receipt(tmp_path / "b3", windows["eligible"])
    second, _ = score_receipt(tmp_path / "b3", windows["eligible"], start_ns=WINDOW_NS)
    sink = tmp_path / "c0"
    baseline = ProposalLedger(sink)
    assert propose(baseline, first, context, WINDOW_NS).status == "REVIEW_CONTEXT"
    write = ProposalLedger._record
    pid = os.fork()
    if pid == 0:
        def die_after_insert(*args):
            write(*args)
            os._exit(19)

        monkeypatch.setattr(ProposalLedger, "_record", staticmethod(die_after_insert))
        propose(ProposalLedger(sink), second, context, WINDOW_NS + DEVICE_COOLDOWN_NS)
        os._exit(1)
    _, status = os.waitpid(pid, 0)
    assert os.waitstatus_to_exitcode(status) == 19
    after_recovery = propose(ProposalLedger(sink), second, context, WINDOW_NS + DEVICE_COOLDOWN_NS)
    assert after_recovery.status == "REVIEW_CONTEXT"
