"""Core decision engine for HomeNet-AiSS capstone demonstration runtime."""

from __future__ import annotations

import hashlib
from typing import Any, Dict, List, Optional, Union

import numpy as np
import pandas as pd

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.demo.artifact_resolver import DeviceRuntimeArtifacts
from homenet_aiss.policies.actions import PolicyAction
from homenet_aiss.policies.evaluator import evaluate_p0, evaluate_p1, evaluate_p2, evaluate_policy


class OfflineDecisionEngine:
    """Orchestrates 7-step preprocessing, detector scoring, consensus gating, and policy evaluation."""

    def __init__(self, artifacts: DeviceRuntimeArtifacts) -> None:
        self.artifacts = artifacts
        self.feature_names = GovernedContractLoader.FROZEN_115_FEATURE_NAMES

    def _prepare_dataframe(self, raw_input: np.ndarray | pd.DataFrame) -> pd.DataFrame:
        """Validates and formats raw input into a DataFrame matching the canonical 115 features."""
        if isinstance(raw_input, np.ndarray):
            if raw_input.ndim == 1:
                raw_input = raw_input.reshape(1, -1)
            if raw_input.shape[1] != 115:
                raise ValueError(f"Expected 115 features, got array of shape {raw_input.shape}")
            df = pd.DataFrame(raw_input, columns=self.feature_names)
        elif isinstance(raw_input, pd.DataFrame):
            if list(raw_input.columns) != self.feature_names:
                # If columns do not match, check if length is 115 and re-assign if unnamed
                if raw_input.shape[1] != 115:
                    raise ValueError(f"Expected 115 columns, got DataFrame with {raw_input.shape[1]} columns")
                df = raw_input.copy()
                df.columns = self.feature_names
            else:
                df = raw_input.copy()
        else:
            raise TypeError(f"Unsupported input type: {type(raw_input).__name__}. Expected numpy array or DataFrame.")
        return df

    def evaluate(
        self,
        raw_input: np.ndarray | pd.DataFrame,
        v: int = 0,
        d: int = 0,
        policy: str = "all",
        context_preset: str | None = None,
        row_offset: int = 0,
    ) -> list[dict[str, Any]]:
        """Evaluates one or more flow vectors through preprocessing, detectors, consensus, and policies.

        Args:
            raw_input: Raw 115-feature array or DataFrame.
            v: Vulnerability context score (0..3).
            d: Device criticality score (0..3).
            policy: Policy to evaluate ("P0", "P1", "P2", or "all").
            context_preset: Context preset name (e.g. "CTX_LOW", "CTX_HIGH") if used.
            row_offset: Row index offset for reporting.

        Returns:
            List of structured dictionary records containing all decision stages.
        """
        df_raw = self._prepare_dataframe(raw_input)
        num_rows = len(df_raw)

        # 1. Preprocess raw input
        X_scaled = self.artifacts.preprocessor.transform(df_raw)

        # 2. Isolation Forest scoring
        if_scores = self.artifacts.if_detector.decision_function(X_scaled)
        if_decisions = (if_scores > self.artifacts.if_threshold).astype(int)

        # 3. Autoencoder scoring
        ae_scores = self.artifacts.ae_detector.decision_function(X_scaled)
        ae_decisions = (ae_scores > self.artifacts.ae_threshold).astype(int)

        # 4. Detector agreement consensus
        consensus_array = (if_decisions == ae_decisions).astype(int)

        r = v + d
        records: list[dict[str, Any]] = []

        for i in range(num_rows):
            row_idx = row_offset + i
            s_if = float(if_scores[i])
            a_if = int(if_decisions[i])
            s_ae = float(ae_scores[i])
            a_ae = int(ae_decisions[i])
            c_val = int(consensus_array[i])

            p0_act = evaluate_p0(a=a_if)
            p1_act = evaluate_p1(a=a_if, v=v, d=d)
            p2_act = evaluate_p2(a=a_if, v=v, d=d, c=c_val)

            policy_decisions = {
                "P0": p0_act.name,
                "P1": p1_act.name,
                "P2": p2_act.name,
            }

            policy_severities = {
                "P0": int(p0_act.value),
                "P1": int(p1_act.value),
                "P2": int(p2_act.value),
            }

            if policy == "all":
                selected_policy = "all"
                final_action = p2_act.name
            elif policy in ("P0", "P1", "P2"):
                selected_policy = policy
                final_action = policy_decisions[policy]
            else:
                raise ValueError(f"Unsupported policy selection: '{policy}'. Supported: P0, P1, P2, all")

            record = {
                "schema_version": "1.0.0",
                "mode": "OFFLINE_DEMO",
                "action_mode": "SIMULATED_OFFLINE",
                "device_name": self.artifacts.device_name,
                "row_index": row_idx,
                "manifest_id": self.artifacts.manifest_id,
                "feature_schema_hash": self.artifacts.feature_schema_hash,
                "detector_results": {
                    "isolation_forest": {
                        "score": s_if,
                        "threshold": self.artifacts.if_threshold,
                        "anomaly_decision": a_if,
                    },
                    "autoencoder": {
                        "seed": self.artifacts.ae_seed,
                        "architecture": self.artifacts.ae_architecture,
                        "score": s_ae,
                        "threshold": self.artifacts.ae_threshold,
                        "anomaly_decision": a_ae,
                    },
                    "detector_consensus": {
                        "c": c_val,
                        "agreement": bool(c_val == 1),
                        "semantic_role": "uncalibrated_model_agreement_reliability_proxy",
                    },
                },
                "context": {
                    "vulnerability_score_v": v,
                    "device_criticality_d": d,
                    "composite_risk_r": r,
                    "preset": context_preset,
                },
                "policy_decisions": policy_decisions,
                "policy_severities": policy_severities,
                "selected_policy": selected_policy,
                "final_action": final_action,
            }
            records.append(record)

        return records
