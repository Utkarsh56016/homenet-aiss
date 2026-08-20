"""Test to ensure .planning/STATE.md preserves valid GSD YAML frontmatter and required fields."""

from __future__ import annotations

from pathlib import Path


def test_gsd_state_yaml_frontmatter():
    state_path = Path(".planning/STATE.md")
    assert state_path.exists(), ".planning/STATE.md must exist"

    content = state_path.read_text(encoding="utf-8")
    assert content.startswith("---"), ".planning/STATE.md must begin with YAML frontmatter delimiter '---'"

    parts = content.split("---", 2)
    assert len(parts) >= 3, ".planning/STATE.md must contain opening and closing '---' frontmatter delimiters"

    frontmatter_text = parts[1].strip()
    fm_lines = frontmatter_text.splitlines()

    # Parse simple key-value YAML frontmatter without external yaml library
    fm_keys = set()
    for line in fm_lines:
        line_clean = line.strip()
        if ":" in line_clean and not line_clean.startswith("#"):
            key = line_clean.split(":", 1)[0].strip()
            fm_keys.add(key)

    required_keys = ["gsd_state_version", "milestone", "current_phase", "status", "progress"]
    for k in required_keys:
        assert k in fm_keys, f"Frontmatter missing required key '{k}'"


def test_b6a_governance_state_reconciliation():
    """Assert .planning/STATE.md contains reconciled B6-A corrective governance state fields."""
    state_path = Path(".planning/STATE.md")
    content = state_path.read_text(encoding="utf-8")

    assert "status: B6A_CORRECTIVE_REVIEW_COMPLETE" in content, (
        "STATE.md must specify status: B6A_CORRECTIVE_REVIEW_COMPLETE"
    )
    assert "B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK" in content, (
        "STATE.md must specify disposition B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK"
    )
    assert "B6B_AWAITING_HUMAN_AUTHORIZATION" in content, (
        "STATE.md must specify B6-B status as B6B_AWAITING_HUMAN_AUTHORIZATION"
    )
    assert "SUFFICIENT_WITH_REQUIRED_B5_EXTENSION" in content, (
        "STATE.md must contain B5 metadata compatibility disposition: SUFFICIENT_WITH_REQUIRED_B5_EXTENSION"
    )
    assert "Await human authorization for B6-B after B6-A corrective review." in content, (
        "STATE.md Pending Todos must state 'Await human authorization for B6-B after B6-A corrective review.'"
    )
    assert "FlowBuilder" not in content, (
        "STATE.md must not contain stale 'FlowBuilder' terminology"
    )
