"""Strict contracts for isolated deception and controlled redirection."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
import hashlib
import ipaddress
import json
import re
from typing import Any


DECEPTION_SCHEMA = "HOMENET_AISS_DECEPTION_V1_2026-12-04"
MAX_TTL_SECONDS = 300
_IDENTITY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")


class DeceptionContractError(ValueError):
    """Raised when an isolation, interaction or redirect contract is unsafe."""


class DeceptionSessionState(str, Enum):
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    STOPPING = "STOPPING"
    STOPPED = "STOPPED"
    FAILED = "FAILED"


class DeceptionGroundTruth(str, Enum):
    UNKNOWN = "UNKNOWN"
    BENIGN = "BENIGN"
    CONFIRMED_ADVERSARIAL = "CONFIRMED_ADVERSARIAL"
    AMBIGUOUS = "AMBIGUOUS"


def _utc(value: datetime | None = None) -> str:
    stamp = value or datetime.now(timezone.utc)
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise DeceptionContractError("timestamps must be timezone-aware")
    return stamp.astimezone(timezone.utc).isoformat()


def _ipv4(value: str, field: str) -> ipaddress.IPv4Address:
    try:
        address = ipaddress.ip_address(value)
    except ValueError as exc:
        raise DeceptionContractError(f"{field} must be a valid IPv4 address") from exc
    if not isinstance(address, ipaddress.IPv4Address):
        raise DeceptionContractError(f"{field} must be IPv4")
    return address


@dataclass(frozen=True)
class IsolationContract:
    """The operator-sealed boundary a deception provider must satisfy."""

    namespace: str
    namespace_inode: int
    host_namespace_inode: int
    management_bind: str = "127.0.0.1"
    evidence_directory: str = "deception-evidence"
    protected_cidrs: tuple[str, ...] = ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
    approved_redirect_cidrs: tuple[str, ...] = ()
    redirect_interfaces: tuple[str, ...] = ("ha-r0",)
    allow_redirect: bool = False

    def validate(self) -> None:
        if not _IDENTITY.fullmatch(self.namespace) or self.namespace.lower() in {"host", "root", "default"}:
            raise DeceptionContractError("deception namespace identity is invalid or host-like")
        if type(self.namespace_inode) is not int or self.namespace_inode <= 0:
            raise DeceptionContractError("namespace inode must be a positive integer")
        if type(self.host_namespace_inode) is not int or self.host_namespace_inode <= 0:
            raise DeceptionContractError("host namespace inode must be a positive integer")
        if self.namespace_inode == self.host_namespace_inode:
            raise DeceptionContractError("deception namespace must differ from host namespace")
        bind = _ipv4(self.management_bind, "management_bind")
        if not bind.is_loopback:
            raise DeceptionContractError("management_bind must be loopback")
        if not self.evidence_directory or self.evidence_directory.startswith("/"):
            raise DeceptionContractError("evidence directory must be relative to the sealed runtime root")
        if not self.protected_cidrs:
            raise DeceptionContractError("protected network boundaries must be explicit")
        for cidr in self.protected_cidrs:
            network = ipaddress.ip_network(cidr, strict=False)
            if network.prefixlen == 0:
                raise DeceptionContractError("a default route boundary is not permitted")
        if not self.redirect_interfaces or any(
            not _IDENTITY.fullmatch(value) or value.lower().startswith("host")
            for value in self.redirect_interfaces
        ):
            raise DeceptionContractError("redirect interface allowlist is invalid")
        for cidr in self.approved_redirect_cidrs:
            network = ipaddress.ip_network(cidr, strict=False)
            if network.prefixlen == 0:
                raise DeceptionContractError("approved redirect scope cannot be a default route")

    def as_dict(self) -> dict[str, Any]:
        self.validate()
        return asdict(self) | {"protected_cidrs": list(self.protected_cidrs)}


@dataclass(frozen=True)
class DeceptionSession:
    session_id: str
    provider: str
    protocol: str
    started_at_utc: str
    state: DeceptionSessionState
    source_identity: str = "UNKNOWN"
    ground_truth: DeceptionGroundTruth = DeceptionGroundTruth.UNKNOWN
    provenance: str = "OBSERVED_INTERACTION"
    isolation_namespace: str | None = None
    correlation_event_id: str | None = None

    def validate(self) -> None:
        if not _IDENTITY.fullmatch(self.session_id):
            raise DeceptionContractError("session_id is invalid")
        if not _IDENTITY.fullmatch(self.provider) or not _IDENTITY.fullmatch(self.protocol):
            raise DeceptionContractError("provider and protocol identities are invalid")
        if self.provenance not in {"OBSERVED_INTERACTION", "FIXTURE_ONLY"}:
            raise DeceptionContractError("unknown interaction provenance")
        datetime.fromisoformat(self.started_at_utc)


@dataclass(frozen=True)
class DeceptionInteraction:
    interaction_id: str
    session_id: str
    event_type: str
    observed_at_utc: str
    source_identity: str = "UNKNOWN"
    payload_sha256: str = ""
    provider: str = "loopback"
    provenance: str = "OBSERVED_INTERACTION"
    ground_truth: DeceptionGroundTruth = DeceptionGroundTruth.UNKNOWN
    ambiguity_reason: str | None = None
    correlation_event_id: str | None = None

    def validate(self) -> None:
        for field_name, value in (("interaction_id", self.interaction_id), ("session_id", self.session_id), ("event_type", self.event_type)):
            if not _IDENTITY.fullmatch(value):
                raise DeceptionContractError(f"{field_name} is invalid")
        datetime.fromisoformat(self.observed_at_utc)
        if self.payload_sha256 and not re.fullmatch(r"[0-9a-f]{64}", self.payload_sha256):
            raise DeceptionContractError("payload_sha256 must be a lowercase SHA-256 digest")
        if self.provenance not in {"OBSERVED_INTERACTION", "FIXTURE_ONLY"}:
            raise DeceptionContractError("unknown interaction provenance")
        if self.ground_truth == DeceptionGroundTruth.AMBIGUOUS and not self.ambiguity_reason:
            raise DeceptionContractError("ambiguous interactions require a reason")

    def as_dict(self) -> dict[str, Any]:
        self.validate()
        return asdict(self) | {"state": None, "ground_truth": self.ground_truth.value}


@dataclass(frozen=True)
class RedirectProposal:
    action_id: str
    event_id: str
    session_id: str
    source_identity: str
    original_destination: str
    redirect_destination: str
    namespace: str
    interface: str
    ttl_seconds: int = 30
    authorization_reference: str | None = None
    execution_mode: str = "DRY_RUN"

    def validate(self, isolation: IsolationContract) -> None:
        isolation.validate()
        for field_name, value in (("action_id", self.action_id), ("event_id", self.event_id), ("session_id", self.session_id), ("source_identity", self.source_identity)):
            if not _IDENTITY.fullmatch(value):
                raise DeceptionContractError(f"{field_name} is invalid")
        if self.namespace != isolation.namespace:
            raise DeceptionContractError("redirect namespace does not match sealed isolation")
        if self.interface not in isolation.redirect_interfaces:
            raise DeceptionContractError("redirect interface is not allowlisted")
        original = _ipv4(self.original_destination, "original_destination")
        redirect = _ipv4(self.redirect_destination, "redirect_destination")
        if redirect.is_loopback or redirect.is_unspecified or redirect.is_multicast:
            raise DeceptionContractError("redirect destination is not a routable deception endpoint")
        approved = any(redirect in ipaddress.ip_network(cidr, strict=False)
                       for cidr in isolation.approved_redirect_cidrs)
        protected = any(redirect in ipaddress.ip_network(cidr, strict=False)
                        for cidr in isolation.protected_cidrs)
        if protected and not approved:
            raise DeceptionContractError("redirect destination is inside a protected network")
        if not approved:
            raise DeceptionContractError("redirect destination is outside the approved deception scope")
        if original == redirect:
            raise DeceptionContractError("redirect destination must differ from original destination")
        if type(self.ttl_seconds) is not int or not 1 <= self.ttl_seconds <= MAX_TTL_SECONDS:
            raise DeceptionContractError("redirect TTL is outside the approved bound")
        if self.execution_mode not in {"DRY_RUN", "LAB_EXECUTE"}:
            raise DeceptionContractError("unknown redirect execution mode")
        if self.execution_mode == "LAB_EXECUTE" and not isolation.allow_redirect:
            raise DeceptionContractError("redirect is disabled by the isolation contract")
        if self.execution_mode == "LAB_EXECUTE" and not self.authorization_reference:
            raise DeceptionContractError("LAB_EXECUTE redirect requires an authorization reference")

    def digest(self, isolation: IsolationContract) -> str:
        self.validate(isolation)
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@dataclass(frozen=True)
class RedirectReceipt:
    action_id: str
    status: str
    effect: str
    execution_mode: str
    final_state: str
    expires_at_utc: str | None = None
    correlation_event_id: str | None = None
    error: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)
