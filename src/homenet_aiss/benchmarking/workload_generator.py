"""Representative BENIGN_VALIDATION workload generator and manifest serializer for RQ1 resource benchmarking."""

from __future__ import annotations

import datetime
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from homenet_aiss.core.config import ExecutionMode, PartitionRole
from homenet_aiss.core.errors import SplitIntegrityError, WorkloadIntegrityError
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.data.split_manager import SplitManager


class RepresentativeWorkloadGenerator:
    """Generates deterministic BENIGN_VALIDATION raw and preprocessed workload fixtures for all 9 devices."""

    GOVERNED_VALIDATION_COUNTS: dict[str, int] = {
        "Danmini_Doorbell": 9909,
        "Ecobee_Thermostat": 2622,
        "Ennio_Doorbell": 7820,
        "Philips_B120N10_Baby_Monitor": 35048,
        "Provision_PT_737E_Security_Camera": 12430,
        "Provision_PT_838_Security_Camera": 19702,
        "Samsung_SNH_1011_N_Webcam": 10430,
        "SimpleHome_XCS7_1002_WHT_Security_Camera": 9317,
        "SimpleHome_XCS7_1003_WHT_Security_Camera": 3905,
    }
    GOVERNED_TOTAL_VALIDATION_ROWS: int = 111183

    def __init__(
        self,
        resolver: DatasetResolver | None = None,
        output_dir: Path | str | None = None,
        freeze_manifest_path: Path | str | None = None,
        repo_root: Path | str | None = None,
    ) -> None:
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[3]).resolve()
        self.resolver = resolver or DatasetResolver(repo_root=self.repo_root)
        self.split_manager = SplitManager(resolver=self.resolver, execution_mode=ExecutionMode.DEVELOPMENT_VALIDATION)

        if output_dir is None:
            self.output_dir = self.repo_root / "research" / "workloads" / "rq1-resource"
        else:
            self.output_dir = Path(output_dir).resolve()

        if freeze_manifest_path is None:
            self.freeze_manifest_path = self.repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
        else:
            self.freeze_manifest_path = Path(freeze_manifest_path).resolve()

    @staticmethod
    def compute_sha256(file_path: Path) -> str:
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    def generate_and_serialize_fixtures(
        self,
        base_artifacts_dir: Path | str = "experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001",
    ) -> dict[str, Any]:
        """Generates raw and preprocessed validation fixtures for all 9 devices, asserting exact row counts."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        base_artifacts_p = Path(base_artifacts_dir).resolve()

        with open(self.freeze_manifest_path, "r", encoding="utf-8") as f:
            freeze_manifest = json.load(f)

        devices = list(self.GOVERNED_VALIDATION_COUNTS.keys())
        device_fixtures_meta: dict[str, Any] = {}
        total_rows_generated = 0

        for dev in devices:
            # 1. Load exact BENIGN_VALIDATION partition via SplitManager
            val_df = self.split_manager.load_benign_partition(dev, PartitionRole.BENIGN_VALIDATION)
            row_count = len(val_df)
            expected_count = self.GOVERNED_VALIDATION_COUNTS[dev]

            if row_count != expected_count:
                raise SplitIntegrityError(
                    f"Validation row count mismatch for {dev}: expected {expected_count}, observed {row_count}"
                )

            total_rows_generated += row_count

            # Load frozen preprocessor
            preproc_rel = freeze_manifest["devices"][dev]["preprocessor"]["relative_path"]
            preproc_p = base_artifacts_p / preproc_rel
            preprocessor = TrackAPreprocessor.load(preproc_p)

            # Raw feature array (115 columns)
            raw_matrix = val_df.to_numpy(dtype=np.float32)
            if raw_matrix.shape[1] != 115:
                raise WorkloadIntegrityError(f"Expected 115 features for {dev}, got {raw_matrix.shape[1]}")

            # Preprocessed feature array
            scaled_matrix = preprocessor.transform(val_df).astype(np.float32)

            # Partition range metadata
            benign_csv_path = self.resolver.get_benign_csv_path(dev)
            total_benign_rows = sum(1 for _ in open(benign_csv_path, "r")) - 1  # subtract header
            ranges = SplitManager.compute_partition_ranges(total_benign_rows)
            v_start, v_end = ranges[PartitionRole.BENIGN_VALIDATION.value]

            # Serialize raw fixture
            raw_file = self.output_dir / f"workload_raw_{dev}.npz"
            np.savez_compressed(
                raw_file,
                device=dev,
                source_partition="BENIGN_VALIDATION",
                row_start_offset=v_start,
                row_end_offset=v_end,
                row_count=row_count,
                feature_count=115,
                features=raw_matrix,
            )
            raw_sha = self.compute_sha256(raw_file)

            # Serialize preprocessed fixture
            scaled_file = self.output_dir / f"workload_preprocessed_{dev}.npz"
            np.savez_compressed(
                scaled_file,
                device=dev,
                source_partition="BENIGN_VALIDATION",
                row_start_offset=v_start,
                row_end_offset=v_end,
                row_count=row_count,
                feature_count=115,
                features=scaled_matrix,
            )
            scaled_sha = self.compute_sha256(scaled_file)

            device_fixtures_meta[dev] = {
                "device": dev,
                "row_count": row_count,
                "feature_count": 115,
                "validation_start_idx": v_start,
                "validation_end_idx": v_end,
                "raw_fixture_path": str(raw_file.name),
                "raw_fixture_sha256": raw_sha,
                "preprocessed_fixture_path": str(scaled_file.name),
                "preprocessed_fixture_sha256": scaled_sha,
                "preprocessor_sha256": freeze_manifest["devices"][dev]["preprocessor"]["sha256"],
            }

        if total_rows_generated != self.GOVERNED_TOTAL_VALIDATION_ROWS:
            raise SplitIntegrityError(
                f"Total validation rows mismatch: expected {self.GOVERNED_TOTAL_VALIDATION_ROWS}, got {total_rows_generated}"
            )

        manifest_data = {
            "workload_id": "WORKLOAD-RQ1-BENIGN-VAL-111183-V1",
            "source_dataset_id": "DS-NBAIOT-UCI-2018",
            "source_partition": "BENIGN_VALIDATION",
            "generation_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "total_devices": len(devices),
            "total_validation_rows": total_rows_generated,
            "final_test_rows_accessed": 0,
            "freeze_id": freeze_manifest.get("freeze_id", "HN-AISS-FREEZE-TRACK-A-20260816-001"),
            "device_fixtures": device_fixtures_meta,
        }

        manifest_file = self.output_dir / "workload-manifest.json"
        with open(manifest_file, "w", encoding="utf-8") as f:
            json.dump(manifest_data, f, indent=2)

        master_sha = self.compute_sha256(manifest_file)

        return {
            "manifest_file": str(manifest_file),
            "master_workload_manifest_sha256": master_sha,
            "total_rows_generated": total_rows_generated,
            "device_fixtures": device_fixtures_meta,
        }
