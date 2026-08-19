"""Unit and governance tests for Phase B6-A Live 115-Feature Semantic Compatibility Lock."""

from __future__ import annotations

import json
from pathlib import Path
import pytest

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.data.schema_verifier import SchemaVerifier

REPO_ROOT = Path(__file__).resolve().parents[1]
COMPAT_DIR = REPO_ROOT / "research" / "compatibility"


def test_frozen_115_feature_count_and_schema_hash():
    """Verify the authoritative feature list contains exactly 115 features matching frozen hash."""
    loader = GovernedContractLoader(REPO_ROOT)
    features = loader.get_115_feature_names()
    assert len(features) == 115
    assert len(set(features)) == 115, "Feature names must be unique"

    digest = loader.get_frozen_schema_digest()
    assert digest == SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256
    assert digest == "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983"


def test_b6a_frozen_manifest_integrity():
    """Verify the machine-readable frozen feature manifest matches loader and schema verifier."""
    manifest_p = COMPAT_DIR / "b6a-frozen-feature-manifest.json"
    assert manifest_p.is_file(), f"Manifest file missing at {manifest_p}"

    with open(manifest_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["total_feature_count"] == 115
    assert data["schema_header_sha256"] == SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256

    features = [item["name"] for item in data["features"]]
    assert features == GovernedContractLoader.FROZEN_115_FEATURE_NAMES

    # Verify family counts
    families = data["feature_families"]
    assert families["MI_dir"]["feature_count"] == 15
    assert families["H"]["feature_count"] == 15
    assert families["HH"]["feature_count"] == 35
    assert families["HH_jit"]["feature_count"] == 15
    assert families["HpHp"]["feature_count"] == 35


def test_b6a_compatibility_matrix_schema_and_completeness():
    """Verify machine-readable compatibility matrix covers all 115 features with valid fields."""
    matrix_p = COMPAT_DIR / "b6a-115-feature-compatibility-matrix.json"
    assert matrix_p.is_file(), f"Compatibility matrix missing at {matrix_p}"

    with open(matrix_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["total_features"] == 115
    items = data["matrix"]
    assert len(items) == 115

    required_keys = {
        "feature_index",
        "feature_name",
        "frozen_feature_family",
        "primary_source",
        "source_code_reference",
        "required_packet_fields",
        "required_state_key",
        "required_window_or_decay",
        "required_update_equation",
        "directionality",
        "initialization_semantics",
        "ordering_dependency",
        "live_reproducibility_status",
        "implementation_complexity",
        "unresolved_questions",
        "compatibility_risk",
    }

    allowed_statuses = {
        "EXACTLY_REPRODUCIBLE",
        "REPRODUCIBLE_WITH_VERIFIED_IMPLEMENTATION",
        "PARTIAL_SEMANTIC_MATCH",
        "NOT_REPRODUCIBLE_FROM_CURRENT_B5_INPUT",
        "SEMANTICS_UNRESOLVED",
    }

    seen_indices = set()
    seen_names = set()

    for item in items:
        assert required_keys.issubset(set(item.keys())), f"Missing keys in item: {item}"
        idx = item["feature_index"]
        name = item["feature_name"]

        assert idx not in seen_indices, f"Duplicate feature index {idx}"
        assert name not in seen_names, f"Duplicate feature name {name}"
        assert name == GovernedContractLoader.FROZEN_115_FEATURE_NAMES[idx]

        seen_indices.add(idx)
        seen_names.add(name)

        status = item["live_reproducibility_status"]
        assert status in allowed_statuses, f"Invalid status '{status}' for feature '{name}'"


def test_b6a_lock_document_structure():
    """Verify lock document contains mandatory sections."""
    lock_p = COMPAT_DIR / "b6a-115-feature-compatibility-lock.md"
    assert lock_p.is_file(), f"Lock document missing at {lock_p}"

    text = lock_p.read_text(encoding="utf-8")
    mandatory_sections = [
        "## 2. Facts",
        "## 3. Evidence",
        "## 4. Assumptions",
        "## 5. Unknowns & Unresolved Points",
        "## 6. Risks",
        "## 7. Decision & Gate Disposition",
        "B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK",
    ]
    for sec in mandatory_sections:
        assert sec in text, f"Lock document missing section: {sec}"
