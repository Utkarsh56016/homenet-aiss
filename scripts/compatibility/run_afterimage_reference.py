"""Reference Oracle Harness for B6-B1 AfterImage Parity.

Executes upstream AfterImage.py (pinned commit 28a654b5) on deterministic test sequences
and produces immutable golden vector fixtures.

Usage:
    python scripts/compatibility/run_afterimage_reference.py
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

# Ensure repository root is on sys.path
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.reference.AfterImage import incStat, incStat_cov


def generate_golden_vectors() -> dict:
    """Generate comprehensive golden test cases from upstream AfterImage implementation."""
    test_cases = []

    # -----------------------------------------------------------------------
    # Case 1: 1D Basic Stream (single lambda, multiple timestamps)
    # -----------------------------------------------------------------------
    for lam in [5.0, 3.0, 1.0, 0.1, 0.01]:
        stat = incStat(Lambda=lam, init_time=0.0, isTypeDiff=False)
        obs_sequence = [
            (100.0, 1.0),
            (150.0, 1.5),
            (200.0, 2.0),
            (250.0, 3.0),
            (300.0, 3.0),   # Equal timestamp delta (dt=0)
            (280.0, 3.5),   # Negative timestamp delta (dt < 0)
            (120.0, 5.0),   # Positive timestamp delta
        ]
        history = []
        for val, t in obs_sequence:
            stat.update(val, t)
            history.append({
                "val": val,
                "timestamp": t,
                "weight": stat.weight(),
                "mean": stat.mean(),
                "var": stat.var(),
                "std": stat.std(),
            })
        test_cases.append({
            "case_id": f"1D_basic_lambda_{lam}",
            "type": "1D_standard",
            "lambda": lam,
            "is_type_diff": False,
            "history": history,
        })

    # -----------------------------------------------------------------------
    # Case 2: 1D Jitter Stream (isTypeDiff = True)
    # -----------------------------------------------------------------------
    for lam in [5.0, 1.0, 0.01]:
        stat_jit = incStat(Lambda=lam, init_time=0.0, isTypeDiff=True)
        obs_sequence = [
            (0.0, 1.0),
            (0.0, 1.2),
            (0.0, 1.5),
            (0.0, 1.5),   # Equal timestamp (dt=0)
            (0.0, 1.4),   # Negative delta
            (0.0, 2.0),   # Positive delta
        ]
        history = []
        for val, t in obs_sequence:
            stat_jit.update(val, t)
            history.append({
                "val": val,
                "timestamp": t,
                "weight": stat_jit.weight(),
                "mean": stat_jit.mean(),
                "var": stat_jit.var(),
                "std": stat_jit.std(),
            })
        test_cases.append({
            "case_id": f"1D_jitter_lambda_{lam}",
            "type": "1D_jitter",
            "lambda": lam,
            "is_type_diff": True,
            "history": history,
        })

    # -----------------------------------------------------------------------
    # Case 3: 2D Covariance / PCC / Radius / Magnitude Stream
    # -----------------------------------------------------------------------
    for lam in [5.0, 1.0, 0.01]:
        stat_A = incStat(Lambda=lam, init_time=0.0, isTypeDiff=False)
        stat_B = incStat(Lambda=lam, init_time=0.0, isTypeDiff=False)
        cov_stat = incStat_cov(stat_A, stat_B, init_time=0.0)

        paired_obs = [
            (10.0, 100.0, 1.0),
            (20.0, 200.0, 2.0),
            (15.0, 150.0, 3.0),
            (25.0, 250.0, 3.0),   # dt = 0
            (30.0, 300.0, 4.0),
            (5.0,   50.0, 5.0),
        ]
        history = []
        for val_A, val_B, t in paired_obs:
            cov_stat.update_cov(val_A, val_B, t)
            history.append({
                "val_A": val_A,
                "val_B": val_B,
                "timestamp": t,
                "weight_A": stat_A.weight(),
                "mean_A": stat_A.mean(),
                "var_A": stat_A.var(),
                "std_A": stat_A.std(),
                "weight_B": stat_B.weight(),
                "mean_B": stat_B.mean(),
                "var_B": stat_B.var(),
                "std_B": stat_B.std(),
                "cov": cov_stat.cov(),
                "pcc": cov_stat.pcc(),
                "radius": cov_stat.radius(),
                "magnitude": cov_stat.magnitude(),
                "CF3": cov_stat.CF3,
                "w3": cov_stat.w3,
            })
        test_cases.append({
            "case_id": f"2D_cov_lambda_{lam}",
            "type": "2D_covariance",
            "lambda": lam,
            "history": history,
        })

    # -----------------------------------------------------------------------
    # Case 4: Zero Variance / Edge Case PCC
    # -----------------------------------------------------------------------
    stat_A = incStat(Lambda=1.0, init_time=0.0)
    stat_B = incStat(Lambda=1.0, init_time=0.0)
    cov_stat = incStat_cov(stat_A, stat_B, init_time=0.0)
    # First update: var = 0 for single item
    cov_stat.update_cov(42.0, 42.0, 1.0)
    edge_case_1 = {
        "mean_A": stat_A.mean(),
        "var_A": stat_A.var(),
        "std_A": stat_A.std(),
        "cov": cov_stat.cov(),
        "pcc": cov_stat.pcc(),
        "radius": cov_stat.radius(),
        "magnitude": cov_stat.magnitude(),
    }
    test_cases.append({
        "case_id": "2D_edge_zero_variance",
        "type": "edge_case",
        "lambda": 1.0,
        "single_obs": edge_case_1,
    })

    return {
        "metadata": {
            "reference_repository": "ymirsky/Kitsune-py",
            "reference_commit_AfterImage": "28a654b5813936380d264c0934136efda672174a",
            "test_case_count": len(test_cases),
        },
        "test_cases": test_cases,
    }


def main():
    fixture_dir = REPO_ROOT / "tests" / "fixtures" / "b6b1"
    fixture_dir.mkdir(parents=True, exist_ok=True)
    out_file = fixture_dir / "golden_vectors.json"

    data = generate_golden_vectors()
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(f"Golden vectors successfully generated and written to: {out_file}")
    print(f"Total test cases generated: {data['metadata']['test_case_count']}")


if __name__ == "__main__":
    main()
