"""Synthetic-only B2 framework checks with no research data or artifact paths."""

from dataclasses import replace
import json

import numpy as np
import pytest
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from homenet_aiss.lab_live.b1_contract import WINDOW_NS, digest
from homenet_aiss.lab_live.b2_candidate import (
    ALGORITHMS,
    TestDataset,
    TestWindow,
    calibrate,
    evaluate_held_out,
    exact_binomial_bounds,
    fit_candidate,
    score_development,
)


def fixture(role, index, count, *, device_id="synthetic-a", label="BENIGN", episode_id=None):
    return TestWindow(
        role=role, device_id=device_id, run_id=role, acquisition_block="block-" + role,
        segment_id="segment-" + role, source_sha256=digest(["source", role]),
        capture_parent_sha256=digest(["parent", role]), start_ns=index * WINDOW_NS,
        record_sha256s=tuple(digest([device_id, index, i]) for i in range(count)),
        label=label, features=(float(count), index % 3 / 2, float(64 + index % 5)),
        episode_id=episode_id, binding_sha256=digest(["fixture-binding", device_id]),
    )


@pytest.fixture
def dataset():
    train = [fixture("TRAIN", i, 2 + i % 5) for i in range(15)]
    dev = [fixture("DEVELOPMENT", 30, 120)]
    calibration = [fixture("CALIBRATION", 40 + i, 1 + i % 7) for i in range(14)]
    held_out = [
        fixture("HELD_OUT", 60, 10),
        fixture("HELD_OUT", 61, 11),
        fixture("HELD_OUT", 62, 1),
        fixture("HELD_OUT", 63, 13),
        fixture("HELD_OUT", 64, 14, label="DEVIATION", episode_id="observed"),
        replace(fixture("HELD_OUT", 65, 14, label="DEVIATION", episode_id="excluded"),
                features=None, record_sha256s=(), exclusion_reason="UNKNOWN_COVERAGE"),
    ]
    return TestDataset(tuple(train + dev + calibration + held_out))


def fit(dataset, algorithm="COUNT_MAD"):
    return fit_candidate(algorithm, dataset, device_id="synthetic-a", purpose="TEST_ONLY")


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_in_memory_candidates_and_deterministic_manifests(dataset, algorithm):
    candidate = fit(dataset, algorithm)
    same = fit(TestDataset(tuple(reversed(dataset.windows))), algorithm)
    assert candidate.model_sha256 == same.model_sha256
    assert candidate.manifest["purpose"] == "TEST_ONLY"
    assert digest(json.loads(json.dumps(candidate.manifest))) == candidate.model_sha256
    result = calibrate(candidate, dataset, purpose="TEST_ONLY")
    assert calibrate(same, dataset, purpose="TEST_ONLY") == result
    assert result.threshold_sha256 == digest(result.manifest)
    assert result.is_anomalous(result.threshold) is False
    assert result.is_anomalous(result.threshold + 1.0) is True
    assert np.isfinite(candidate.score((13.0, 0.5, 70.0)))


def test_isolation_forest_numeric_state_matches_estimator(dataset):
    candidate = fit(dataset, "ISOLATION_FOREST")
    raw = np.asarray([row.features for row in dataset.select("TRAIN", "synthetic-a")])
    scaler = StandardScaler().fit(raw)
    original = IsolationForest(n_estimators=100, max_samples="auto", n_jobs=1, random_state=42)
    original.fit(scaler.transform(raw))
    points = ((4., .5, 65.), (100., 0., 90.), (2., 1., 64.))
    expected = -original.score_samples(scaler.transform(points))
    assert tuple(map(candidate.score, points)) == pytest.approx(expected, abs=1e-12)


def test_train_and_calibration_only_provenance(dataset):
    candidate = fit(dataset)
    baseline = calibrate(candidate, dataset, purpose="TEST_ONLY")
    dev = dataset.select("DEVELOPMENT", "synthetic-a")[0]
    changed = TestDataset(tuple(replace(row, features=(row.features[0], .25, 66.0))
                                if row.role in ("DEVELOPMENT", "HELD_OUT") and row.features is not None else row
                                for row in dataset.windows))
    assert fit(changed).model_sha256 == candidate.model_sha256
    assert calibrate(candidate, changed, purpose="TEST_ONLY") == baseline
    assert score_development(candidate, dataset, purpose="TEST_ONLY") == (candidate.score(dev.features),)
    with pytest.raises(ValueError, match="threshold changed"):
        evaluate_held_out(candidate, replace(baseline, threshold=99.0), dataset, purpose="TEST_ONLY")


@pytest.mark.parametrize("identity", ["run_id", "acquisition_block", "segment_id", "source_sha256",
                                      "capture_parent_sha256", "record_sha256s", "start_ns"])
def test_cross_device_split_leakage(identity):
    first = fixture("TRAIN", 1, 2)
    second = fixture("HELD_OUT", 100, 2, device_id="synthetic-b")
    with pytest.raises(ValueError, match="split leakage"):
        TestDataset((first, replace(second, **{identity: getattr(first, identity)})))


def test_parent_hash_cannot_reappear_as_derived_source():
    first = fixture("TRAIN", 1, 2)
    second = fixture("HELD_OUT", 100, 2)
    with pytest.raises(ValueError, match="reused capture"):
        TestDataset((first, replace(second, source_sha256=first.capture_parent_sha256)))


def test_within_split_counterparts_allowed_and_duplicate_device_rejected():
    first = fixture("TRAIN", 1, 2)
    counterpart = replace(first, device_id="synthetic-b")
    assert TestDataset((first, counterpart)).windows == (first, counterpart)
    with pytest.raises(ValueError, match="duplicate packet attribution"):
        TestDataset((first, replace(first, start_ns=2 * WINDOW_NS)))


def test_operational_rejection_and_degenerate_sets(dataset):
    with pytest.raises(ValueError, match="TEST_ONLY"):
        fit_candidate("COUNT_MAD", dataset, purpose="LIVE", device_id="synthetic-a")
    with pytest.raises(ValueError, match="provenance"):
        replace(dataset.windows[0], source_kind="LIVE_CAPTURE_EVENT")
    with pytest.raises(ValueError, match="invalid feature vector"):
        replace(dataset.windows[0], features=(2.0, float("nan"), 64.0))
    with pytest.raises(ValueError, match="synthetic training"):
        fit(TestDataset((dataset.windows[0],)))
    train = dataset.select("TRAIN", "synthetic-a")
    with pytest.raises(ValueError, match="synthetic calibration"):
        calibrate(fit(dataset), TestDataset(train), purpose="TEST_ONLY")
    constant = tuple(fixture("CALIBRATION", 50 + i, 7) for i in range(12))
    with pytest.raises(ValueError, match="degenerate synthetic calibration"):
        calibrate(fit(dataset), TestDataset(train + constant), purpose="TEST_ONLY")


def test_held_out_metrics_account_for_excluded_episode(dataset):
    candidate = fit(dataset)
    result = evaluate_held_out(candidate, calibrate(candidate, dataset, purpose="TEST_ONLY"),
                              dataset, purpose="TEST_ONLY")
    assert result["planned_windows"] == 6
    assert result["eligible_windows"] == 5
    assert result["excluded_by_reason"] == {"UNKNOWN_COVERAGE": 1}
    assert result["scheduled_deviation_episodes"] == 2
    assert result["deviation_episode_recall"] == .5
    assert result["false_flag_windows"] == 3
    assert result["false_alert_episodes"] == 2
    assert result["eligible_window_fpr"] == .75
    assert result["benign_sessions_with_alert"] == 1
    assert "REQUIRE" in result["intervals"]


def test_exact_one_sided_bounds_and_independence_requirements():
    assert exact_binomial_bounds(0, 30, independent=True) == pytest.approx((0, 1 - .05 ** (1/30)))
    assert exact_binomial_bounds(30, 30, independent=True) == pytest.approx((.05 ** (1/30), 1))
    for successes, trials, independence in ((5, 2, True), (0, 0, True), (1, 30, False), (True, 2, True)):
        with pytest.raises(ValueError, match="independent"):
            exact_binomial_bounds(successes, trials, independent=independence)


def test_candidate_rejects_mutable_state_and_cycles(dataset):
    count = fit(dataset)
    with pytest.raises(ValueError, match="immutable"):
        replace(count, count_parameters=list(count.count_parameters))
    forest = fit(dataset, "ISOLATION_FOREST")
    tree = next(tree for tree in forest.trees if len(tree.left) > 1)
    with pytest.raises(ValueError, match="tree child"):
        replace(tree, left=(0, *tree.left[1:]))
    manifest = forest.manifest
    manifest["learned_state_sha256"] = "0" * 64
    assert forest.manifest["learned_state_sha256"] != manifest["learned_state_sha256"]


def test_unobserved_benign_session_does_not_dilute_false_alert_fraction(dataset):
    model = fit(dataset)
    calibration = calibrate(model, dataset, purpose="TEST_ONLY")
    baseline = evaluate_held_out(model, calibration, dataset, purpose="TEST_ONLY")
    missing = replace(fixture("HELD_OUT", 66, 3), run_id="unobserved-run", features=None,
                      record_sha256s=(), exclusion_reason="UNKNOWN_COVERAGE")
    result = evaluate_held_out(model, calibration, TestDataset(dataset.windows + (missing,)),
                               purpose="TEST_ONLY")
    assert result["benign_sessions_unobserved"] == 1
    assert result["benign_session_count"] == baseline["benign_session_count"] + 1
    assert result["benign_session_any_alert_fraction"] == baseline["benign_session_any_alert_fraction"]
