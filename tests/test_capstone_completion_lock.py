"""
tests/test_capstone_completion_lock.py
Regression tests for Capstone Requirements Traceability & Completion Lock audit.
"""

import json
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_completion_lock_audit_artifacts_exist():
    json_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.json"
    md_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.md"
    plan_path = REPO_ROOT / ".planning/CAPSTONE_COMPLETION_PLAN.md"

    assert json_path.exists()
    assert md_path.exists()
    assert plan_path.exists()


def test_completion_lock_requirements_schema_and_uniqueness():
    json_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))

    reqs = data["requirements_matrix"]
    assert len(reqs) >= 28

    seen_ids = set()
    allowed_statuses = [
        "IMPLEMENTED_AND_VERIFIED",
        "IMPLEMENTED_NOT_LIVE_VALIDATED",
        "PARTIALLY_IMPLEMENTED",
        "DESIGN_ONLY",
        "NOT_IMPLEMENTED",
        "DEFERRED_BY_RESEARCH_GOVERNANCE",
        "DEFERRED_HARDWARE_UNAVAILABLE",
        "SUPERSEDED_BY_VALIDATED_DESIGN",
    ]
    allowed_classes = [
        "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE",
        "RESEARCH_REQUIRED",
        "DEMO_REQUIRED",
        "OPTIONAL_PRODUCTIZATION",
        "DEFERRED_WITH_JUSTIFICATION",
        "SUPERSEDED_WITH_DOCUMENTED_REASON",
    ]

    for r in reqs:
        req_id = r["req_id"]
        assert req_id not in seen_ids, f"Duplicate requirement ID: {req_id}"
        seen_ids.add(req_id)

        assert r["current_status"] in allowed_statuses, f"Invalid status {r['current_status']} for {req_id}"
        assert r["primary_classification"] in allowed_classes, f"Invalid class {r['primary_classification']} for {req_id}"
        assert isinstance(r["scientific_req"], bool)
        assert isinstance(r["capstone_demo_req"], bool)
        assert len(r["acceptance_criteria"]) > 0
        assert len(r["next_engineering_phase"]) > 0


def test_governed_deferrals_and_survey_status():
    json_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))

    meta = data["audit_meta"]
    assert meta["survey_requirement_status"] == "SURVEY_NOT_REQUIRED_BY_SOURCES"
    assert meta["hardware_jetson_status"] == "DEFERRED_HARDWARE_UNAVAILABLE_ARM64_PORTABLE"
    assert meta["rq3_adaptation_status"] == "DEFERRED_BY_RESEARCH_GOVERNANCE"
