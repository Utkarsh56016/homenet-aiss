"""60/20/20 per-device contiguous split manager with process-guard final-test access protection."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, Optional, Tuple
import pandas as pd

from homenet_aiss.core.config import ExecutionMode, PartitionRole
from homenet_aiss.core.errors import FinalTestAccessBlockedError, SplitIntegrityError
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.data.schema_verifier import SchemaVerifier


# Exact integer row counts verified in Phase 0 split contract (SPLIT-NBAIOT-UCI-PROPOSED-001)
FROZEN_BENIGN_COUNTS: dict[str, dict[str, int]] = {
    "Danmini_Doorbell": {"total": 49548, "train": 29728, "validation": 9909, "final_test": 9911},
    "Ecobee_Thermostat": {"total": 13113, "train": 7867, "validation": 2622, "final_test": 2624},
    "Ennio_Doorbell": {"total": 39100, "train": 23460, "validation": 7820, "final_test": 7820},
    "Philips_B120N10_Baby_Monitor": {"total": 175240, "train": 105144, "validation": 35048, "final_test": 35048},
    "Provision_PT_737E_Security_Camera": {"total": 62154, "train": 37292, "validation": 12430, "final_test": 12432},
    "Provision_PT_838_Security_Camera": {"total": 98514, "train": 59108, "validation": 19702, "final_test": 19704},
    "Samsung_SNH_1011_N_Webcam": {"total": 52150, "train": 31290, "validation": 10430, "final_test": 10430},
    "SimpleHome_XCS7_1002_WHT_Security_Camera": {"total": 46585, "train": 27951, "validation": 9317, "final_test": 9317},
    "SimpleHome_XCS7_1003_WHT_Security_Camera": {"total": 19528, "train": 11716, "validation": 3905, "final_test": 3907},
}


class SplitManager:
    """Manages contiguous partition index ranges and enforces final-test isolation."""

    def __init__(
        self,
        resolver: DatasetResolver | None = None,
        execution_mode: ExecutionMode = ExecutionMode.DEVELOPMENT_VALIDATION,
    ) -> None:
        self.resolver = resolver or DatasetResolver()
        self.execution_mode = execution_mode

    @staticmethod
    def compute_partition_ranges(total_rows: int) -> dict[str, tuple[int, int]]:
        """Calculates 60/20/20 contiguous index ranges [start, end) preserving source order."""
        train_count = math.floor(0.60 * total_rows)
        val_count = math.floor(0.20 * total_rows)
        test_count = total_rows - train_count - val_count

        train_range = (0, train_count)
        val_range = (train_count, train_count + val_count)
        test_range = (train_count + val_count, total_rows)

        return {
            "BENIGN_TRAIN": train_range,
            "BENIGN_VALIDATION": val_range,
            "BENIGN_FINAL_TEST": test_range,
        }

    def load_benign_partition(
        self,
        device_name: str,
        role: PartitionRole,
        authorization_token: str | None = None,
    ) -> pd.DataFrame:
        """Loads the requested benign partition while enforcing process-guard final-test protection."""
        if role in (PartitionRole.BENIGN_FINAL_TEST, PartitionRole.ATTACK_FINAL_TEST):
            if self.execution_mode != ExecutionMode.FINAL_EVALUATION or authorization_token != "AUTHORIZED_FINAL_EVALUATION_PHASE3":
                raise FinalTestAccessBlockedError(
                    f"Access to {role.value} is blocked under {self.execution_mode.value}. "
                    "Final-test evaluation is prohibited during Phase 1A development and validation."
                )

        csv_path = self.resolver.get_benign_csv_path(device_name)
        if not csv_path.is_file():
            raise FileNotFoundError(f"Benign traffic CSV not found for {device_name} at {csv_path}")

        raw_df = pd.read_csv(csv_path)
        cleaned_df = SchemaVerifier.clean_and_validate_dataframe(raw_df)

        total_rows = len(cleaned_df)
        ranges = self.compute_partition_ranges(total_rows)

        # Integrity verification against frozen counts if present
        if device_name in FROZEN_BENIGN_COUNTS:
            expected = FROZEN_BENIGN_COUNTS[device_name]
            if total_rows != expected["total"]:
                raise SplitIntegrityError(
                    f"Total rows for {device_name} mismatch: expected {expected['total']}, got {total_rows}"
                )

        start_idx, end_idx = ranges[role.value]
        return cleaned_df.iloc[start_idx:end_idx].copy().reset_index(drop=True)

    def get_train_data(self, device_name: str) -> pd.DataFrame:
        """Public API for retrieving BENIGN_TRAIN partition."""
        return self.load_benign_partition(device_name, PartitionRole.BENIGN_TRAIN)

    def get_validation_data(self, device_name: str) -> pd.DataFrame:
        """Public API for retrieving BENIGN_VALIDATION partition."""
        return self.load_benign_partition(device_name, PartitionRole.BENIGN_VALIDATION)
