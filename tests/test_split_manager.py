"""Test 60/20/20 contiguous split ranges and exact row counts."""

import pytest
from homenet_aiss.data.split_manager import SplitManager, FROZEN_BENIGN_COUNTS


def test_compute_partition_ranges():
    # Test on Danmini doorbell (49548 rows)
    ranges = SplitManager.compute_partition_ranges(49548)
    assert ranges["BENIGN_TRAIN"] == (0, 29728)
    assert ranges["BENIGN_VALIDATION"] == (29728, 39638)
    assert ranges["BENIGN_FINAL_TEST"] == (39638, 49548)
    
    # Assert non-overlapping and contiguous
    assert ranges["BENIGN_TRAIN"][1] == ranges["BENIGN_VALIDATION"][0]
    assert ranges["BENIGN_VALIDATION"][1] == ranges["BENIGN_FINAL_TEST"][0]
    assert ranges["BENIGN_FINAL_TEST"][1] == 49548


def test_frozen_benign_counts_match_all_devices():
    total_train = sum(d["train"] for d in FROZEN_BENIGN_COUNTS.values())
    total_val = sum(d["validation"] for d in FROZEN_BENIGN_COUNTS.values())
    total_test = sum(d["final_test"] for d in FROZEN_BENIGN_COUNTS.values())
    total_benign = sum(d["total"] for d in FROZEN_BENIGN_COUNTS.values())
    
    assert total_train == 333556
    assert total_val == 111183
    assert total_test == 111193
    assert total_benign == 555932
