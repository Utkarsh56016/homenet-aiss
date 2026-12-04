"""Replaceable, rootless deception and interaction-evidence boundaries.

The default provider binds only to loopback and never executes commands or
changes routing.  Namespace-local providers may be injected only after a
separate operator authorization and isolation seal.
"""

from homenet_aiss.deception.contracts import (
    DECEPTION_SCHEMA,
    DeceptionGroundTruth,
    DeceptionInteraction,
    DeceptionSession,
    DeceptionSessionState,
    IsolationContract,
    RedirectProposal,
    RedirectReceipt,
)
from homenet_aiss.deception.evidence import DeceptionEvidenceStore
from homenet_aiss.deception.provider import DeceptionProvider, LoopbackDeceptionProvider
from homenet_aiss.deception.redirect import RedirectGateway, RedirectExecutor, SimulatedRedirectExecutor

__all__ = [
    "DECEPTION_SCHEMA",
    "DeceptionEvidenceStore",
    "DeceptionGroundTruth",
    "DeceptionInteraction",
    "DeceptionProvider",
    "DeceptionSession",
    "DeceptionSessionState",
    "IsolationContract",
    "LoopbackDeceptionProvider",
    "RedirectExecutor",
    "RedirectGateway",
    "RedirectProposal",
    "RedirectReceipt",
    "SimulatedRedirectExecutor",
]
