"""Development-Validation Integration Runner for RQ2 Policy Evaluation.

Invariants:
1. Operates strictly in DEVELOPMENT_VALIDATION mode over BENIGN_VALIDATION data.
2. Refuses and fails closed if BENIGN_FINAL_TEST or ATTACK_FINAL_TEST are requested.
3. Cryptographically verifies RQ2 research contract SHA, freeze ID, and amendment ID before data access.
4. Cryptographically verifies frozen Track A preprocessor, IF, and AE artifacts (zero fitting/tuning).
5. Processes all 5 governed AE seeds [42, 1337, 2026, 7, 99] across all 9 devices.
6. Evaluates detector signals once per row/seed and reuses them across both controlled contexts.
7. Streams chunks into PolicyMetricsAccumulator and writes append-only raw shards via RQ2EvidenceLedger.
8. Distinguishes DEVELOPMENT_ENGINEERING_METRIC from formal research outcomes (RQ2_RESULTS = UNKNOWN).
"""

from __future__ import annotations

from dataclasses import dataclass
import datetime
import hashlib
import json
from pathlib import Path
from typing import Any, Final, Iterator, Sequence
import numpy as np
import pandas as pd

from homenet_aiss.core.config import ExecutionMode, PartitionRole
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import (
    ArtifactIntegrityError,
    ContractParityError,
    FinalTestAccessBlockedError,
    ManifestIntegrityError,
    SplitIntegrityError,
)
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.data.schema_verifier import SchemaVerifier
from homenet_aiss.data.split_manager import SplitManager
from homenet_aiss.evaluation.detector_adapter import (
    GOVERNED_AE_SEEDS,
    GOVERNED_DEVICES,
    DetectorSignalAdapter,
    DetectorSignals,
)
from homenet_aiss.evaluation.policy_metrics import (
    HierarchicalMetricsSummary,
    PolicyMetricsAccumulator,
)
from homenet_aiss.evaluation.row_evaluator import (
    MatchedRowEvaluator,
    MatchedRowEvaluation,
)
from homenet_aiss.ledger.rq2_evidence_ledger import (
    DEFAULT_CHUNK_SIZE,
    GOVERNED_AMENDMENT_ID,
    GOVERNED_CONTRACT_SHA256,
    GOVERNED_FREEZE_ID,
    RQ2_RAW_EVIDENCE_SCHEMA_VERSION,
    RQ2EvidenceLedger,
)

FROZEN_BENIGN_VALIDATION_COUNTS: Final[dict[str, int]] = {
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

TOTAL_BENIGN_VALIDATION_ROWS: Final[int] = 111183


@dataclass(frozen=True)
class RQ2DevelopmentRunResult:
    """Immutable result metadata from a development-validation integration execution."""

    run_id: str
    attempt_dir: Path
    execution_mode: str
    contract_sha: str
    freeze_id: str
    amendment_id: str
    devices_processed: list[str]
    seeds_processed: list[int]
    total_source_rows_processed: int
    total_row_evaluations: int
    shards_written: int
    final_test_rows_accessed: int
    status: str
    hierarchical_metrics_summary: dict[str, Any]
    metric_classification: str = "DEVELOPMENT_ENGINEERING_METRIC"


class RQ2Runner:
    """Orchestrates RQ2 policy evaluation pipeline execution from frozen artifacts."""

    def __init__(
        self,
        execution_mode: ExecutionMode = ExecutionMode.DEVELOPMENT_VALIDATION,
        data_dir: Path | str | None = None,
        output_root: Path | str | None = None,
        base_artifacts_dir: Path | str | None = None,
        freeze_manifest_path: Path | str | None = None,
        repo_root: Path | str | None = None,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
    ) -> None:
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[3]).resolve()
        self.execution_mode = execution_mode
        self.chunk_size = chunk_size
        self.data_dir = data_dir
        self.output_root = output_root

        if base_artifacts_dir is not None:
            self.base_artifacts_dir = Path(base_artifacts_dir).resolve()
        else:
            self.base_artifacts_dir = None

        if freeze_manifest_path is not None:
            self.freeze_manifest_path = Path(freeze_manifest_path).resolve()
        else:
            self.freeze_manifest_path = (
                self.repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
            ).resolve()

        # Fail-closed guard: block any execution mode other than DEVELOPMENT_VALIDATION in this increment
        if self.execution_mode != ExecutionMode.DEVELOPMENT_VALIDATION:
            raise FinalTestAccessBlockedError(
                f"Execution mode {self.execution_mode.value} is strictly blocked in RQ2-IMPL-07. "
                "Only DEVELOPMENT_VALIDATION is authorized. Final-test execution requires formal authorization under RQ2-IMPL-08."
            )

        self.resolver = DatasetResolver(data_dir=self.data_dir, repo_root=self.repo_root)
        self.split_manager = SplitManager(resolver=self.resolver, execution_mode=self.execution_mode)
        self.ledger = RQ2EvidenceLedger(output_root=self.output_root, repo_root=self.repo_root)
        self.row_evaluator = MatchedRowEvaluator()

    def _verify_contract_identity(self) -> None:
        """Verifies that research contracts and freeze manifests match governed identities."""
        contract_path = self.repo_root / "research" / "contracts" / "rq2-policy-evaluation-contract.json"
        if not contract_path.is_file():
            raise ContractParityError(f"RQ2 policy evaluation contract not found at {contract_path}")

        h = hashlib.sha256()
        with open(contract_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        actual_sha = h.hexdigest()

        if actual_sha != GOVERNED_CONTRACT_SHA256:
            raise ContractParityError(
                f"Contract SHA mismatch: expected {GOVERNED_CONTRACT_SHA256}, got {actual_sha}"
            )

        freeze_path = self.repo_root / "research" / "gates" / "rq2-contract-freeze.json"
        if not freeze_path.is_file():
            raise ContractParityError(f"RQ2 contract freeze gate not found at {freeze_path}")

        with open(freeze_path, "r", encoding="utf-8") as f:
            freeze_data = json.load(f)

        if freeze_data.get("freeze_id") != GOVERNED_FREEZE_ID:
            raise ContractParityError(
                f"Freeze ID mismatch: expected {GOVERNED_FREEZE_ID}, got {freeze_data.get('freeze_id')}"
            )
        if freeze_data.get("contract_sha256") != GOVERNED_CONTRACT_SHA256:
            raise ContractParityError(
                f"Freeze gate contract SHA mismatch: expected {GOVERNED_CONTRACT_SHA256}, got {freeze_data.get('contract_sha256')}"
            )
        if freeze_data.get("governed_amendment_id") != GOVERNED_AMENDMENT_ID:
            raise ContractParityError(
                f"Amendment ID mismatch: expected {GOVERNED_AMENDMENT_ID}, got {freeze_data.get('governed_amendment_id')}"
            )

    def _generate_dev_run_id(self, date_str: str | None = None, sequence_num: int = 1) -> str:
        """Generates a dedicated development integration run ID to preserve formal experiment ID namespace."""
        if date_str is None:
            date_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
        return f"DEV-RQ2-INTEGRATION-{date_str}-{sequence_num:03d}"

    def run_development_validation(
        self,
        devices: Sequence[str] | None = None,
        ae_seeds: Sequence[int] | None = None,
        max_rows_per_device: int | None = None,
        attempt_num: int = 1,
        date_str: str | None = None,
    ) -> RQ2DevelopmentRunResult:
        """Executes development-validation integration pipeline over BENIGN_VALIDATION data.

        Args:
            devices: Subset of devices to evaluate (defaults to all 9 GOVERNED_DEVICES).
            ae_seeds: Subset of seeds to evaluate (defaults to all 5 GOVERNED_AE_SEEDS).
            max_rows_per_device: Optional cap on rows per device for rapid integration testing.
            attempt_num: Attempt sequence number.
            date_str: Optional date string for run ID.

        Returns:
            RQ2DevelopmentRunResult with execution metadata and development metrics.
        """
        # 1. Contract verification
        self._verify_contract_identity()

        # 2. Scope & Target selection
        target_devices = list(devices or GOVERNED_DEVICES)
        target_seeds = list(ae_seeds or GOVERNED_AE_SEEDS)

        for dev in target_devices:
            if dev not in GOVERNED_DEVICES:
                raise ValueError(f"Unknown device {dev!r}. Must be in {GOVERNED_DEVICES}")
        for s in target_seeds:
            if s not in GOVERNED_AE_SEEDS:
                raise ValueError(f"Unapproved AE seed {s!r}. Must be in {GOVERNED_AE_SEEDS}")

        run_id = self._generate_dev_run_id(date_str=date_str, sequence_num=attempt_num)
        attempt_info = self.ledger.create_attempt(
            experiment_id=run_id,
            attempt_num=attempt_num,
            config={
                "execution_mode": self.execution_mode.value,
                "target_devices": target_devices,
                "target_seeds": target_seeds,
                "max_rows_per_device": max_rows_per_device,
                "chunk_size": self.chunk_size,
            },
        )
        attempt_dir = attempt_info["attempt_dir"]

        shards_written = 0
        total_source_rows = 0
        total_evaluations = 0
        accumulator = PolicyMetricsAccumulator(formal_mode=False)

        try:
            for dev_name in target_devices:
                # 3. Load Benign Validation partition
                val_df = self.split_manager.load_benign_partition(
                    device_name=dev_name,
                    role=PartitionRole.BENIGN_VALIDATION,
                )

                if max_rows_per_device is not None:
                    val_df = val_df.iloc[:max_rows_per_device].copy()

                n_rows = len(val_df)
                total_source_rows += n_rows
                source_file_id = f"{dev_name}_benign_validation.csv"

                # 4. Load verified preprocessor from adapter
                first_adapter = DetectorSignalAdapter(
                    device_name=dev_name,
                    ae_seed=target_seeds[0],
                    repo_root=self.repo_root,
                    base_artifacts_dir=self.base_artifacts_dir,
                )
                preproc = first_adapter.preprocessor
                if preproc is None:
                    raise ArtifactIntegrityError(f"Preprocessor missing from adapter for {dev_name}")
                x_val = preproc.transform(val_df)

                if x_val.shape[1] != 115:
                    raise ArtifactIntegrityError(f"Preprocessed features must have 115 columns, got {x_val.shape[1]}")

                # 5. Evaluate all requested AE seeds
                for seed in target_seeds:
                    # Instantiating adapter verifies artifact digests
                    adapter = (
                        first_adapter
                        if seed == target_seeds[0]
                        else DetectorSignalAdapter(
                            device_name=dev_name,
                            ae_seed=seed,
                            repo_root=self.repo_root,
                            base_artifacts_dir=self.base_artifacts_dir,
                            preprocessor=preproc,
                        )
                    )

                    # 6. Stream through chunks
                    for chunk_start in range(0, n_rows, self.chunk_size):
                        chunk_end = min(chunk_start + self.chunk_size, n_rows)
                        chunk_x = x_val[chunk_start:chunk_end]
                        chunk_indices = list(range(chunk_start, chunk_end))

                        # Evaluate detector signals
                        signals_list = adapter.evaluate_signals_batch(chunk_x, is_preprocessed=True)

                        chunk_evaluations: list[MatchedRowEvaluation] = []
                        for local_idx, signals in enumerate(signals_list):
                            src_idx = chunk_indices[local_idx]
                            row_eval = self.row_evaluator.evaluate_row(
                                device_name=dev_name,
                                source_file_id=source_file_id,
                                source_order_index=src_idx,
                                partition=PartitionRole.BENIGN_VALIDATION.value,
                                ground_truth=0,
                                attack_family=None,
                                attack_subtype=None,
                                signals=signals,
                            )
                            chunk_evaluations.append(row_eval)

                        # Accumulate metrics
                        accumulator.update_batch(chunk_evaluations)
                        total_evaluations += len(chunk_evaluations)

                        # Write raw shard
                        chunk_idx = chunk_start // self.chunk_size
                        self.ledger.write_raw_shard(
                            attempt_dir=attempt_dir,
                            partition=PartitionRole.BENIGN_VALIDATION.value,
                            device_name=dev_name,
                            ae_seed=seed,
                            chunk_index=chunk_idx,
                            evaluations=chunk_evaluations,
                        )
                        shards_written += 1

            # 7. Finalize derived metrics and manifests
            hierarchical_summary = accumulator.finalize()
            import dataclasses
            summary_dict = dataclasses.asdict(hierarchical_summary)
            summary_dict["classification"] = "DEVELOPMENT_ENGINEERING_METRIC"
            summary_dict["governance_notice"] = (
                "This metric summary was computed on BENIGN_VALIDATION during development integration. "
                "It is NOT a formal RQ2 research finding and must not be used to evaluate H2."
            )

            self.ledger.save_derived_hierarchical_summary(attempt_dir, summary_dict)
            self.ledger.mark_attempt_completed(attempt_dir, derived_summary=summary_dict)
            self.ledger.verify_attempt_integrity(attempt_dir)

        except Exception as e:
            # Mark attempt failed and preserve partial raw evidence
            self.ledger.mark_attempt_failed(attempt_dir, error_info=str(e))
            raise

        return RQ2DevelopmentRunResult(
            run_id=run_id,
            attempt_dir=attempt_dir,
            execution_mode=self.execution_mode.value,
            contract_sha=GOVERNED_CONTRACT_SHA256,
            freeze_id=GOVERNED_FREEZE_ID,
            amendment_id=GOVERNED_AMENDMENT_ID,
            devices_processed=target_devices,
            seeds_processed=target_seeds,
            total_source_rows_processed=total_source_rows,
            total_row_evaluations=total_evaluations,
            shards_written=shards_written,
            final_test_rows_accessed=0,
            status="COMPLETED",
            hierarchical_metrics_summary=summary_dict,
        )


# Alias
RQ2DevelopmentRunner = RQ2Runner
