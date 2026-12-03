"""In-memory, synthetic-only candidate fitting and grouped evaluation for Milestone B."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass, field
from hashlib import sha256
from heapq import nsmallest
import math
from pathlib import Path
import re
import sys

import numpy as np
from scipy.stats import beta
import sklearn
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score
from sklearn.preprocessing import StandardScaler

from .b1_contract import MAX_TIME_NS, SCHEMA, WINDOW_NS, digest
from .b1_windows import FEATURE_SHA256, MAX_FRAME_RECORDS, vector_sha256

TEST_ONLY = "TEST_ONLY"
DIRECTION = "HIGHER_IS_MORE_ANOMALOUS"
ROLES = ("TRAIN", "DEVELOPMENT", "CALIBRATION", "HELD_OUT")
ALGORITHMS = ("COUNT_MAD", "KNN5", "ISOLATION_FOREST")
MAX_DATASET_ROWS = 4096
MAX_RECORD_HASHES = MAX_DATASET_ROWS * 4
_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
_HASH = re.compile(r"[0-9a-f]{64}")


def _test_only(purpose: str) -> None:
    if purpose != TEST_ONLY:
        raise ValueError("candidate framework requires explicit TEST_ONLY purpose")


def _features(values) -> tuple[float, float, float]:
    if type(values) not in (list, tuple) or len(values) != 3:
        raise ValueError("invalid B1 feature vector")
    vector_sha256(values)
    count, fraction, size = values
    if not 1 <= count <= MAX_FRAME_RECORDS or int(count) != count or not 0 <= fraction <= 1 or not 42 <= size <= 65549:
        raise ValueError("feature vector outside B1 bounds")
    return float(count), float(fraction), float(size)


@dataclass(frozen=True, slots=True)
class TestWindow:
    """Synthetic schedule, coverage, features, and source lineage for one device."""

    __test__ = False
    role: str
    device_id: str
    run_id: str
    acquisition_block: str
    segment_id: str
    source_sha256: str
    capture_parent_sha256: str
    record_sha256s: tuple[str, ...]
    start_ns: int
    label: str
    features: tuple[float, float, float] | None
    binding_sha256: str
    episode_id: str | None = None
    exclusion_reason: str | None = None
    source_kind: str = "SYNTHETIC_FIXTURE"
    purpose: str = TEST_ONLY

    def __post_init__(self) -> None:
        _test_only(self.purpose)
        if self.source_kind != "SYNTHETIC_FIXTURE" or self.role not in ROLES:
            raise ValueError("unsupported fixture provenance or split role")
        identities = (self.device_id, self.run_id, self.acquisition_block, self.segment_id)
        if any(type(value) is not str or not _IDENTIFIER.fullmatch(value) for value in identities):
            raise ValueError("invalid window identity")
        if type(self.start_ns) is not int or not 0 <= self.start_ns <= MAX_TIME_NS - WINDOW_NS or self.start_ns % WINDOW_NS:
            raise ValueError("window start must identify an aligned five-second bin")
        if type(self.record_sha256s) is not tuple or len(self.record_sha256s) > MAX_FRAME_RECORDS:
            raise ValueError("invalid packet lineage")
        hashes = (self.source_sha256, self.capture_parent_sha256, self.binding_sha256, *self.record_sha256s)
        if any(type(value) is not str or not _HASH.fullmatch(value) for value in hashes):
            raise ValueError("invalid lineage hash")
        if len(set(self.record_sha256s)) != len(self.record_sha256s):
            raise ValueError("duplicate record hash")
        if self.label not in ("BENIGN", "DEVIATION") or (
            self.role in ("TRAIN", "CALIBRATION") and self.label != "BENIGN"
        ):
            raise ValueError("invalid label for split role")
        if self.label == "DEVIATION":
            if type(self.episode_id) is not str or not _IDENTIFIER.fullmatch(self.episode_id):
                raise ValueError("deviation requires a scheduled episode")
        elif self.episode_id is not None:
            raise ValueError("benign windows cannot claim a deviation episode")
        if self.features is None:
            if type(self.exclusion_reason) is not str or not _IDENTIFIER.fullmatch(self.exclusion_reason):
                raise ValueError("ineligible window requires an exclusion reason")
        else:
            if type(self.features) is not tuple:
                raise ValueError("fixture features must be immutable")
            _features(self.features)
            if self.exclusion_reason is not None or self.features[0] != len(self.record_sha256s):
                raise ValueError("eligible fixture requires complete packet lineage")


@dataclass(frozen=True, slots=True)
class TestDataset:
    __test__ = False
    windows: tuple[TestWindow, ...]

    def __post_init__(self) -> None:
        if type(self.windows) is not tuple or not 1 <= len(self.windows) <= MAX_DATASET_ROWS:
            raise ValueError("invalid or oversized synthetic dataset")
        if any(not isinstance(row, TestWindow) for row in self.windows):
            raise ValueError("invalid synthetic window")
        if sum(len(row.record_sha256s) for row in self.windows) > MAX_RECORD_HASHES:
            raise ValueError("synthetic dataset packet lineage capacity reached")

        assignments: dict[tuple[str, str], str] = {}
        window_keys = set()
        device_records = set()
        role_end: dict[str, int] = {}
        bindings: dict[str, str] = {}
        for row in sorted(self.windows, key=lambda item: item.start_ns):
            if bindings.setdefault(row.device_id, row.binding_sha256) != row.binding_sha256:
                raise ValueError("device binding changed within synthetic dataset")
            if any(end > row.start_ns for role, end in role_end.items() if role != row.role):
                raise ValueError("split leakage: overlapping time bins")
            role_end[row.role] = row.start_ns + WINDOW_NS
            key = (row.run_id, row.device_id, row.start_ns)
            if key in window_keys:
                raise ValueError("duplicate device window")
            window_keys.add(key)
            for packet in row.record_sha256s:
                device_record = (row.device_id, packet)
                if device_record in device_records:
                    raise ValueError("duplicate packet attribution for the same device")
                device_records.add(device_record)
            identifiers = [
                ("run", row.run_id), ("block", row.acquisition_block), ("segment", row.segment_id),
                ("capture", row.source_sha256), ("capture", row.capture_parent_sha256),
                *(("record", item) for item in row.record_sha256s),
            ]
            for identity in identifiers:
                if assignments.setdefault(identity, row.role) != row.role:
                    raise ValueError(f"split leakage: reused {identity[0]}")

    def select(self, role: str, device_id: str) -> tuple[TestWindow, ...]:
        if role not in ROLES:
            raise ValueError("unknown split role")
        return tuple(sorted((row for row in self.windows if row.role == role and row.device_id == device_id),
                            key=lambda row: (row.start_ns, row.run_id)))

    def role_digest(self, role: str, device_id: str) -> str:
        return digest({"schema": "B2_TEST_SPLIT_V1", "purpose": TEST_ONLY, "role": role,
                       "device_id": device_id, "windows": [asdict(row) for row in self.select(role, device_id)]})


def _finite_tuple(value, size: int) -> bool:
    return (type(value) is tuple and len(value) == size
            and all(type(item) is float and math.isfinite(item) for item in value))


def _path_normalizer(size: int) -> float:
    if size <= 2:
        return float(size == 2)
    return 2 * (math.log(size - 1) + float(np.euler_gamma)) - 2 * (size - 1) / size


@dataclass(frozen=True, slots=True)
class _Tree:
    features: tuple[int, ...]
    thresholds: tuple[float, ...]
    left: tuple[int, ...]
    right: tuple[int, ...]
    sample_counts: tuple[int, ...]

    def __post_init__(self) -> None:
        n = len(self.features)
        arrays = (self.features, self.thresholds, self.left, self.right, self.sample_counts)
        if not 1 <= n <= 511 or any(type(array) is not tuple or len(array) != n for array in arrays):
            raise ValueError("invalid isolation tree shape")
        for index, (feature, threshold, left, right, count) in enumerate(zip(*arrays)):
            if (type(feature) is not int or type(left) is not int or type(right) is not int
                    or type(count) is not int or not 1 <= count <= 256
                    or type(threshold) is not float or not math.isfinite(threshold)):
                raise ValueError("invalid isolation tree node")
            if left == right == -1:
                if feature != -2:
                    raise ValueError("invalid isolation tree leaf")
            elif not (index < left < n and index < right < n and left != right and 0 <= feature < 3):
                raise ValueError("invalid isolation tree child")

    def path_length(self, point: tuple[float, ...]) -> float:
        index = depth = 0
        while self.left[index] != -1:
            index = (self.left[index] if point[self.features[index]] <= self.thresholds[index]
                     else self.right[index])
            depth += 1
        return depth + _path_normalizer(self.sample_counts[index])


@dataclass(frozen=True, slots=True)
class Candidate:
    algorithm: str
    device_id: str
    binding_sha256: str
    train_manifest_sha256: str
    code_sha256: str
    mean: tuple[float, ...]
    scale: tuple[float, ...]
    count_parameters: tuple[float, ...] = ()
    reference: tuple[tuple[float, ...], ...] = ()
    trees: tuple[_Tree, ...] = ()
    normalizer: float = 0.0
    _state_sha256: str = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.algorithm not in ALGORITHMS or type(self.device_id) is not str or not _IDENTIFIER.fullmatch(self.device_id):
            raise ValueError("invalid candidate identity")
        if any(type(value) is not str or not _HASH.fullmatch(value)
               for value in (self.train_manifest_sha256, self.code_sha256, self.binding_sha256)):
            raise ValueError("invalid candidate provenance")
        tuples = (self.mean, self.scale, self.count_parameters, self.reference, self.trees)
        if any(type(value) is not tuple for value in tuples):
            raise ValueError("candidate state must be immutable")
        if self.algorithm == "COUNT_MAD":
            if (self.mean or self.scale or self.reference or self.trees or self.normalizer != 0
                    or not _finite_tuple(self.count_parameters, 2) or self.count_parameters[1] < 1):
                raise ValueError("invalid robust count state")
        elif (not _finite_tuple(self.mean, 3) or not _finite_tuple(self.scale, 3)
              or min(self.scale) <= 0 or self.count_parameters):
            raise ValueError("invalid training scaler state")
        elif self.algorithm == "KNN5":
            if (not 5 <= len(self.reference) <= MAX_DATASET_ROWS or self.trees or self.normalizer != 0
                    or any(not _finite_tuple(row, 3) for row in self.reference)):
                raise ValueError("invalid bounded neighbor index")
        elif (self.reference or len(self.trees) != 100 or any(type(tree) is not _Tree for tree in self.trees)
              or type(self.normalizer) is not float or not math.isfinite(self.normalizer) or self.normalizer <= 0):
            raise ValueError("invalid isolation forest state")
        state = {"mean": self.mean, "scale": self.scale, "count_parameters": self.count_parameters,
                 "reference": self.reference, "trees": [asdict(tree) for tree in self.trees],
                 "normalizer": self.normalizer}
        object.__setattr__(self, "_state_sha256", digest(state))

    @property
    def manifest(self) -> dict:
        return {
            "schema": "B2_TEST_CANDIDATE_V1", "purpose": TEST_ONLY, "feature_schema": SCHEMA,
            "feature_contract_sha256": FEATURE_SHA256, "algorithm": self.algorithm,
            "device_id": self.device_id, "binding_sha256": self.binding_sha256,
            "train_manifest_sha256": self.train_manifest_sha256,
            "learned_state_sha256": self._state_sha256, "code_sha256": self.code_sha256,
            "score_direction": DIRECTION, "fit_parameters": {
                "scale": "TRAIN_ONLY_STANDARD_SCALER" if self.algorithm != "COUNT_MAD" else "TRAIN_ONLY_MAD_FLOOR_1",
                "neighbors": 5 if self.algorithm == "KNN5" else None,
                "trees": 100 if self.algorithm == "ISOLATION_FOREST" else None,
                "seed": 42 if self.algorithm == "ISOLATION_FOREST" else None,
                "workers": 1 if self.algorithm == "ISOLATION_FOREST" else None,
            }, "runtime": {"python": sys.version.split()[0], "numpy": np.__version__,
                           "scikit_learn": sklearn.__version__},
        }

    @property
    def model_sha256(self) -> str:
        return digest(self.manifest)

    def score(self, features) -> float:
        values = _features(features)
        if self.algorithm == "COUNT_MAD":
            median, mad = self.count_parameters
            return abs(values[0] - median) / mad
        point = tuple((value - mean) / scale for value, mean, scale in zip(values, self.mean, self.scale))
        if self.algorithm == "KNN5":
            return sum(nsmallest(5, (math.dist(point, item) for item in self.reference))) / 5
        if self.algorithm == "ISOLATION_FOREST":
            single = tuple(float(np.float32(value)) for value in point)
            return 2.0 ** (-sum(tree.path_length(single) for tree in self.trees) / self.normalizer)
        raise ValueError("unsupported test candidate algorithm")


def fit_candidate(algorithm: str, dataset: TestDataset, *, device_id: str, purpose: str) -> Candidate:
    _test_only(purpose)
    if algorithm not in ALGORITHMS or not isinstance(dataset, TestDataset):
        raise ValueError("invalid test candidate or dataset")
    training = dataset.select("TRAIN", device_id)
    rows = [row.features for row in training if row.features is not None]
    if len(rows) < 5 or len(set(rows)) < 2:
        raise ValueError("insufficient or degenerate synthetic training")
    provenance = {"algorithm": algorithm, "device_id": device_id, "binding_sha256": training[0].binding_sha256,
                  "train_manifest_sha256": dataset.role_digest("TRAIN", device_id),
                  "code_sha256": sha256(Path(__file__).read_bytes()).hexdigest()}
    matrix = np.asarray(rows, dtype=np.float64)
    if algorithm == "COUNT_MAD":
        median = np.median(matrix[:, 0])
        mad = np.median(np.abs(matrix[:, 0] - median))
        if np.ptp(matrix[:, 0]) == 0:
            raise ValueError("degenerate training packet counts")
        return Candidate(**provenance, mean=(), scale=(), count_parameters=(float(median), max(float(mad), 1.0)))

    scaler = StandardScaler().fit(matrix)
    scaled = scaler.transform(matrix)
    parameters = {"mean": tuple(map(float, scaler.mean_)), "scale": tuple(map(float, scaler.scale_))}
    if algorithm == "KNN5":
        return Candidate(**provenance, **parameters, reference=tuple(tuple(map(float, row)) for row in scaled))

    forest = IsolationForest(n_estimators=100, random_state=42, max_samples="auto", n_jobs=1).fit(scaled)
    trees = tuple(_Tree(tuple(map(int, t.tree_.feature)), tuple(map(float, t.tree_.threshold)),
                        tuple(map(int, t.tree_.children_left)), tuple(map(int, t.tree_.children_right)),
                        tuple(map(int, t.tree_.n_node_samples))) for t in forest.estimators_)
    return Candidate(**provenance, **parameters, trees=trees,
                     normalizer=len(trees) * _path_normalizer(forest.max_samples_))


@dataclass(frozen=True, slots=True)
class Calibration:
    model_sha256: str
    calibration_manifest_sha256: str
    threshold: float

    def __post_init__(self) -> None:
        if any(type(value) is not str or not _HASH.fullmatch(value)
               for value in (self.model_sha256, self.calibration_manifest_sha256)):
            raise ValueError("invalid calibration lineage")
        if type(self.threshold) is not float or not math.isfinite(self.threshold) or self.threshold < 0:
            raise ValueError("invalid calibration threshold")

    @property
    def manifest(self) -> dict:
        return {"schema": "B2_TEST_CALIBRATION_V1", "purpose": TEST_ONLY, "model_sha256": self.model_sha256,
                "calibration_manifest_sha256": self.calibration_manifest_sha256,
                "quantile": 0.95, "method": "higher", "comparator": ">", "threshold": self.threshold,
                "score_direction": DIRECTION}

    @property
    def threshold_sha256(self) -> str:
        return digest(self.manifest)

    def is_anomalous(self, score: float) -> bool:
        if type(score) not in (int, float) or not math.isfinite(score) or score < 0:
            raise ValueError("invalid anomaly score")
        return score > self.threshold


def _check_training(candidate: Candidate, dataset: TestDataset) -> None:
    if not isinstance(candidate, Candidate) or not isinstance(dataset, TestDataset):
        raise ValueError("invalid candidate or dataset")
    training = dataset.select("TRAIN", candidate.device_id)
    if (not training or candidate.binding_sha256 != training[0].binding_sha256
            or candidate.train_manifest_sha256 != dataset.role_digest("TRAIN", candidate.device_id)):
        raise ValueError("training lineage changed")


def calibrate(candidate: Candidate, dataset: TestDataset, *, purpose: str) -> Calibration:
    _test_only(purpose)
    _check_training(candidate, dataset)
    rows = dataset.select("CALIBRATION", candidate.device_id)
    scores = [candidate.score(row.features) for row in rows if row.features is not None]
    if len(scores) < 10 or len(set(scores)) < 2:
        raise ValueError("insufficient or degenerate synthetic calibration")
    threshold = float(np.quantile(scores, 0.95, method="higher"))
    return Calibration(candidate.model_sha256, dataset.role_digest("CALIBRATION", candidate.device_id), threshold)


def score_development(candidate: Candidate, dataset: TestDataset, *, purpose: str) -> tuple[float | None, ...]:
    _test_only(purpose)
    _check_training(candidate, dataset)
    return tuple(candidate.score(row.features) if row.features is not None else None
                 for row in dataset.select("DEVELOPMENT", candidate.device_id))


def exact_binomial_bounds(successes: int, trials: int, *, independent: bool) -> tuple[float, float]:
    """One-sided 95% Clopper–Pearson bounds for independently justified units."""
    if independent is not True or type(successes) is not int or type(trials) is not int or not 0 <= successes <= trials or not trials:
        raise ValueError("exact interval requires independent, nonempty, consistent counts")
    lower = float(beta.ppf(0.05, successes, trials - successes + 1)) if successes else 0.0
    upper = float(beta.ppf(0.95, successes + 1, trials - successes)) if successes < trials else 1.0
    return lower, upper


def evaluate_held_out(candidate: Candidate, calibration: Calibration, dataset: TestDataset, *, purpose: str) -> dict:
    """Score held-out synthetic rows with frozen lineage and explicit denominators."""
    _test_only(purpose)
    if not isinstance(calibration, Calibration) or calibration != calibrate(candidate, dataset, purpose=purpose):
        raise ValueError("calibration lineage or threshold changed")
    rows = dataset.select("HELD_OUT", candidate.device_id)
    if not rows:
        raise ValueError("held-out denominator is empty")
    benign_runs = set()
    observed_benign_runs = set()
    flagged_runs = set()
    scheduled_episodes: dict[tuple[str, str], int | None] = {}
    first_episode_window: dict[tuple[str, str], int] = {}
    excluded: dict[str, int] = defaultdict(int)
    score_rows = []
    previous_false_alert: dict[tuple[str, str], int] = {}
    false_episodes = false_flags = benign_eligible = true_flags = deviation_eligible = 0
    for row in rows:
        benign = row.label == "BENIGN"
        episode = (row.run_id, row.episode_id)
        if benign:
            benign_runs.add(row.run_id)
        else:
            scheduled_episodes.setdefault(episode, None)
            first_episode_window.setdefault(episode, row.start_ns)
        if row.features is None:
            excluded[row.exclusion_reason] += 1
            continue
        score = candidate.score(row.features)
        flagged = calibration.is_anomalous(score)
        score_rows.append((int(not benign), score))
        if benign:
            benign_eligible += 1
            observed_benign_runs.add(row.run_id)
            if flagged:
                false_flags += 1
                flagged_runs.add(row.run_id)
                segment = (row.run_id, row.segment_id)
                if previous_false_alert.get(segment) != row.start_ns - WINDOW_NS:
                    false_episodes += 1
                previous_false_alert[segment] = row.start_ns
        else:
            deviation_eligible += 1
            true_flags += int(flagged)
            if flagged and scheduled_episodes[episode] is None:
                scheduled_episodes[episode] = row.start_ns - first_episode_window[episode]

    hits = {"/".join(key): delay for key, delay in scheduled_episodes.items() if delay is not None}
    eligible = len(score_rows)
    alerts = false_flags + true_flags
    return {
        "schema": "B2_TEST_EVALUATION_V1", "purpose": TEST_ONLY, "model_sha256": candidate.model_sha256,
        "threshold_sha256": calibration.threshold_sha256,
        "held_out_manifest_sha256": dataset.role_digest("HELD_OUT", candidate.device_id),
        "planned_windows": len(rows), "eligible_windows": eligible, "eligible_coverage": eligible / len(rows),
        "excluded_by_reason": dict(excluded), "benign_eligible_windows": benign_eligible,
        "deviation_eligible_windows": deviation_eligible, "false_flag_windows": false_flags,
        "true_flag_windows": true_flags, "false_alert_episodes": false_episodes,
        "false_alert_episodes_per_eligible_device_hour": false_episodes / (benign_eligible / 720) if benign_eligible else None,
        "alert_free_eligible_benign_device_hours": (benign_eligible - false_flags) / 720,
        "benign_session_count": len(benign_runs), "benign_sessions_with_alert": len(flagged_runs),
        "benign_sessions_observed": len(observed_benign_runs),
        "benign_sessions_unobserved": len(benign_runs - observed_benign_runs),
        "benign_session_any_alert_fraction": len(flagged_runs) / len(observed_benign_runs)
        if observed_benign_runs else None,
        "scheduled_deviation_episodes": len(scheduled_episodes), "detected_deviation_episodes": len(hits),
        "deviation_episode_recall": len(hits) / len(scheduled_episodes) if scheduled_episodes else None,
        "first_alert_bin_offset_ns": hits,
        "eligible_window_fpr": false_flags / benign_eligible if benign_eligible else None,
        "eligible_window_recall": true_flags / deviation_eligible if deviation_eligible else None,
        "eligible_window_precision": true_flags / alerts if alerts else None,
        "eligible_deviation_prevalence": deviation_eligible / eligible if eligible else None,
        "eligible_window_average_precision": float(average_precision_score(*zip(*score_rows)))
        if benign_eligible and deviation_eligible else None,
        "intervals": "REQUIRE_SEPARATELY_JUSTIFIED_INDEPENDENT_UNITS",
    }
