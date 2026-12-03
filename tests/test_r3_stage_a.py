"""Rootless tests for Stage-A preparation and callback wiring."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from homenet_aiss.ingestion.r3_authorization import AuthorizationBundle, AuthorizationError
from homenet_aiss.ingestion.r3_lab import TopologyPlan
from homenet_aiss.ingestion.r3_stage_a import StageAConfig, StageARunner
from tests.test_r3_authorization import COMMIT, _bundle


class NoSocketSniffer:
    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def start(self):
        return None

    def stop(self):
        return None


def test_stage_a_prepare_refuses_missing_identity_seal(tmp_path):
    plan = TopologyPlan()
    pre = next(iter([_bundle(tmp_path).pre_creation]))
    runner = StageARunner(AuthorizationBundle(pre), StageAConfig(evidence_dir=tmp_path), current_commit=COMMIT)
    with pytest.raises(AuthorizationError):
        runner.prepare()

def test_stage_a_rootless_fake_capture_seals_inconclusive_evidence(tmp_path):
    bundle = _bundle(tmp_path)
    config = StageAConfig(evidence_dir=tmp_path / "evidence", session_id="R3-STAGE-A-ROOTLESS")
    runner = StageARunner(bundle, config, current_commit=COMMIT, sniffer_factory=NoSocketSniffer)
    evidence = runner.run()
    assert evidence.exists()
    assert "R3-STAGE-A-ROOTLESS" in evidence.name
    assert "INCONCLUSIVE" in evidence.read_text()


def test_stage_a_rejects_interface_sealed_in_wrong_namespace(tmp_path):
    bundle = _bundle(tmp_path)
    seal = bundle.post_creation
    assert seal is not None
    payload = {key: value for key, value in seal.as_dict().items() if key != "schema"}
    interfaces = dict(payload["interfaces"])
    interfaces["ha-r0"] = {**interfaces["ha-r0"], "namespace": "hn-aiss-source"}
    from homenet_aiss.ingestion.r3_authorization import PostCreationIdentitySeal

    bad = PostCreationIdentitySeal(**{**payload, "interfaces": interfaces})
    runner = StageARunner(AuthorizationBundle(bundle.pre_creation, bad), StageAConfig(evidence_dir=tmp_path), current_commit=COMMIT)
    with pytest.raises(AuthorizationError):
        runner.prepare()
# End of rootless Stage-A tests.
__all__ = ()
