"""Evaluation thresholding, consensus proxies, ensembles, and detection metrics."""

from homenet_aiss.evaluation.thresholding import ThresholdSelector
from homenet_aiss.evaluation.consensus import DetectorConsensusEvaluator
from homenet_aiss.evaluation.metrics import EvaluationMetrics, DetectionMetrics
from homenet_aiss.evaluation.detector_adapter import (
    DetectorSignalAdapter,
    DetectorSignals,
    GOVERNED_AE_SEEDS,
    GOVERNED_DEVICES,
)
from homenet_aiss.evaluation.row_evaluator import (
    ContextEvaluationResult,
    MatchedRowEvaluation,
    MatchedRowEvaluator,
    format_traffic_unit_id,
)
from homenet_aiss.evaluation.policy_metrics import (
    COMBINED_ACS_POPULATION_WEIGHTING,
    DUAL_FAMILY_DEVICES,
    SINGLE_FAMILY_DEVICES,
    DeviceAttackMetrics,
    DeviceBenignMetrics,
    FamilyAttackMetrics,
    HierarchicalMetricsSummary,
    PolicyMetricsAccumulator,
    PolicyTripletMetrics,
    SeedMacroMetrics,
    SubtypeAttackMetrics,
    canonicalize_family_name,
    canonicalize_subtype_name,
)

__all__ = [
    "ThresholdSelector",
    "DetectorConsensusEvaluator",
    "EvaluationMetrics",
    "DetectionMetrics",
    "DetectorSignalAdapter",
    "DetectorSignals",
    "GOVERNED_AE_SEEDS",
    "GOVERNED_DEVICES",
    "ContextEvaluationResult",
    "MatchedRowEvaluation",
    "MatchedRowEvaluator",
    "format_traffic_unit_id",
    "COMBINED_ACS_POPULATION_WEIGHTING",
    "DUAL_FAMILY_DEVICES",
    "SINGLE_FAMILY_DEVICES",
    "DeviceAttackMetrics",
    "DeviceBenignMetrics",
    "FamilyAttackMetrics",
    "HierarchicalMetricsSummary",
    "PolicyMetricsAccumulator",
    "PolicyTripletMetrics",
    "SeedMacroMetrics",
    "SubtypeAttackMetrics",
    "canonicalize_family_name",
    "canonicalize_subtype_name",
]
