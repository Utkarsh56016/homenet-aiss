"""Phase B6-B1 Clean-Room AfterImage Damped Stream Statistics Engine.

Provides clean-room Python primitives for damped incremental 1D and 2D statistics
strictly adhering to the governed AfterImage reference semantics locked in B6-A.

Reference Baseline:
- Repository: ymirsky/Kitsune-py
- AfterImage.py commit: 28a654b5813936380d264c0934136efda672174a
- netStat.py commit: f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0

NOTICE: Clean-room implementation — does NOT import or vendor upstream codebase files.
"""

from __future__ import annotations

import math
from typing import Dict, Tuple


class DampedStat1D:
    """Clean-room implementation of 1D damped exponential incremental statistic."""

    def __init__(self, decay_lambda: float, init_time: float = 0.0, is_type_diff: bool = False) -> None:
        self.decay_lambda: float = float(decay_lambda)
        self.is_type_diff: bool = bool(is_type_diff)
        self.CF1: float = 0.0
        self.CF2: float = 0.0
        self.w: float = 1e-20
        self.last_timestamp: float = float(init_time)

    def update(self, val: float, timestamp: float) -> None:
        """Update 1D damped state with value and timestamp.

        Order of operations:
        1. If time_diff > 0: calculate decay factor 2^(-lambda * time_diff), decay CF1, CF2, w, and update last_timestamp.
        2. Determine effective value v (if is_type_diff, v = max(time_diff, 0)).
        3. Insert v: CF1 += v, CF2 += v^2, w += 1.
        """
        timestamp = float(timestamp)
        val = float(val)
        time_diff = timestamp - self.last_timestamp

        if time_diff > 0:
            factor = 2.0 ** (-self.decay_lambda * time_diff)
            self.CF1 *= factor
            self.CF2 *= factor
            self.w *= factor
            self.last_timestamp = timestamp

        if self.is_type_diff:
            v = time_diff if time_diff > 0 else 0.0
        else:
            v = val

        self.CF1 += v
        self.CF2 += v ** 2
        self.w += 1.0

    @property
    def weight(self) -> float:
        """Current total weight (decayed accumulator)."""
        return self.w

    @property
    def mean(self) -> float:
        """Current decayed mean."""
        return self.CF1 / self.w

    @property
    def variance(self) -> float:
        """Current decayed variance: abs(CF2 / w - mean^2)."""
        m = self.mean
        return abs(self.CF2 / self.w - m ** 2)

    @property
    def std(self) -> float:
        """Current decayed standard deviation: sqrt(variance)."""
        return math.sqrt(self.variance)


class DampedCovariance:
    """Clean-room implementation of 2D damped exponential residual covariance statistic."""

    def __init__(self, stat_a: DampedStat1D, stat_b: DampedStat1D, init_time: float = 0.0) -> None:
        self.stat_a: DampedStat1D = stat_a
        self.stat_b: DampedStat1D = stat_b
        self.CF3: float = 0.0
        self.w3: float = 1e-20
        self.last_residual: list[float] = [0.0, 0.0]
        self.last_timestamp_cf3: float = float(init_time)

    def update_cov(self, val_a: float, val_b: float, timestamp: float) -> None:
        """Update 2D covariance state using residual-product estimator.

        Order of operations matching reference incStat_cov:
        1. If time_diff > 0: decay CF3 and w3 by factor 2^(-lambda * time_diff), update last_timestamp_cf3.
        2. Record old means: mean_a_old, mean_b_old.
        3. Update 1D stat A with val_a and timestamp.
        4. Update 1D stat B with val_b and timestamp.
        5. Record new mean: mean_a_new.
        6. Compute residuals: res_a = val_a - mean_a_new, res_b = val_b - mean_b_old.
        7. CF3 += res_a * res_b, w3 += 1, update last_residual.
        """
        timestamp = float(timestamp)
        val_a = float(val_a)
        val_b = float(val_b)
        time_diff = timestamp - self.last_timestamp_cf3

        if time_diff > 0:
            factor = 2.0 ** (-self.stat_a.decay_lambda * time_diff)
            self.CF3 *= factor
            self.w3 *= factor
            self.last_timestamp_cf3 = timestamp

        mean_a_old = self.stat_a.mean
        mean_b_old = self.stat_b.mean

        self.stat_a.update(val_a, timestamp)
        self.stat_b.update(val_b, timestamp)

        mean_a_new = self.stat_a.mean

        res_a = val_a - mean_a_new
        res_b = val_b - mean_b_old

        self.CF3 += res_a * res_b
        self.w3 += 1.0
        self.last_residual = [res_a, res_b]

    @property
    def covariance(self) -> float:
        """Current decayed covariance: CF3 / w3."""
        return self.CF3 / self.w3

    @property
    def pcc(self) -> float:
        """Current Pearson Correlation Coefficient: cov / (std_a * std_b) if std_a * std_b > 0 else 0."""
        std_a = self.stat_a.std
        std_b = self.stat_b.std
        denom = std_a * std_b
        if denom == 0.0:
            return 0.0
        return self.covariance / denom

    @property
    def radius(self) -> float:
        """Current reference radius: sqrt(var_a^2 + var_b^2)."""
        var_a = self.stat_a.variance
        var_b = self.stat_b.variance
        return math.sqrt(var_a ** 2 + var_b ** 2)

    @property
    def magnitude(self) -> float:
        """Current reference magnitude: sqrt(mean_a^2 + mean_b^2)."""
        mean_a = self.stat_a.mean
        mean_b = self.stat_b.mean
        return math.sqrt(mean_a ** 2 + mean_b ** 2)


class StreamStatDatabase:
    """Deterministic key-managed state database for 1D and 2D damped statistics.

    Enforces explicit capacity boundaries with deterministic rejection policy.
    """

    def __init__(self, max_capacity: int = 100000) -> None:
        self.max_capacity: int = max_capacity
        self._stats_1d: Dict[Tuple[str, float, bool], DampedStat1D] = {}
        self._stats_2d: Dict[Tuple[str, str, float], DampedCovariance] = {}

    def get_or_create_1d(
        self, key: str, decay_lambda: float, init_time: float = 0.0, is_type_diff: bool = False
    ) -> DampedStat1D:
        full_key = (key, float(decay_lambda), bool(is_type_diff))
        if full_key not in self._stats_1d:
            if len(self._stats_1d) + len(self._stats_2d) >= self.max_capacity:
                raise RuntimeError(
                    f"StreamStatDatabase capacity limit ({self.max_capacity}) reached."
                )
            self._stats_1d[full_key] = DampedStat1D(
                decay_lambda=decay_lambda, init_time=init_time, is_type_diff=is_type_diff
            )
        return self._stats_1d[full_key]

    def get_or_create_2d(
        self,
        key_a: str,
        key_b: str,
        decay_lambda: float,
        init_time: float = 0.0,
    ) -> DampedCovariance:
        full_key = (key_a, key_b, float(decay_lambda))
        if full_key not in self._stats_2d:
            if len(self._stats_1d) + len(self._stats_2d) >= self.max_capacity:
                raise RuntimeError(
                    f"StreamStatDatabase capacity limit ({self.max_capacity}) reached."
                )
            stat_a = self.get_or_create_1d(key_a, decay_lambda, init_time, is_type_diff=False)
            stat_b = self.get_or_create_1d(key_b, decay_lambda, init_time, is_type_diff=False)
            self._stats_2d[full_key] = DampedCovariance(stat_a, stat_b, init_time=init_time)
        return self._stats_2d[full_key]

    @property
    def total_streams(self) -> int:
        return len(self._stats_1d) + len(self._stats_2d)
