"""Typed, separately gated REDIRECT proposal boundary."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Protocol

from homenet_aiss.deception.contracts import IsolationContract, RedirectProposal, RedirectReceipt


class RedirectAuthorizationError(RuntimeError):
    pass


class RedirectExecutor(Protocol):
    def execute(self, proposal: RedirectProposal, isolation: IsolationContract) -> RedirectReceipt: ...
    def rollback(self, proposal: RedirectProposal, isolation: IsolationContract) -> RedirectReceipt: ...


class SimulatedRedirectExecutor:
    """Default executor: records a proposal and never changes routing."""

    def execute(self, proposal: RedirectProposal, isolation: IsolationContract) -> RedirectReceipt:
        proposal.validate(isolation)
        if proposal.execution_mode != "DRY_RUN":
            raise RedirectAuthorizationError("real REDIRECT requires a separately authorized executor")
        expires = (datetime.now(timezone.utc) + timedelta(seconds=proposal.ttl_seconds)).isoformat()
        return RedirectReceipt(proposal.action_id, "PROPOSED", "NO_NETWORK_EFFECT", "DRY_RUN", "AUTHORIZATION_REQUIRED", expires, proposal.event_id)

    def rollback(self, proposal: RedirectProposal, isolation: IsolationContract) -> RedirectReceipt:
        proposal.validate(isolation)
        return RedirectReceipt(proposal.action_id, "NOOP", "NO_NETWORK_EFFECT", proposal.execution_mode, "ROLLED_BACK", None, proposal.event_id)


class RedirectGateway:
    def __init__(self, *, isolation: IsolationContract, executor: RedirectExecutor | None = None) -> None:
        isolation.validate()
        self.isolation = isolation
        self.executor = executor or SimulatedRedirectExecutor()
        self._receipts: dict[str, RedirectReceipt] = {}

    def submit(self, proposal: RedirectProposal) -> RedirectReceipt:
        proposal.validate(self.isolation)
        prior = self._receipts.get(proposal.action_id)
        if prior is not None:
            return prior
        receipt = self.executor.execute(proposal, self.isolation)
        self._receipts[proposal.action_id] = receipt
        return receipt

    def rollback(self, proposal: RedirectProposal) -> RedirectReceipt:
        proposal.validate(self.isolation)
        receipt = self.executor.rollback(proposal, self.isolation)
        self._receipts[proposal.action_id] = receipt
        return receipt
