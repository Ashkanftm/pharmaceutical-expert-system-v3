"""Fail-closed technical authorization contracts for protected operations."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class AuthorizationOutcome(StrEnum):
    PERMIT = "permit"
    DENY = "deny"


@dataclass(frozen=True, slots=True)
class AuthorizationRequest:
    request_id: str
    principal_id: str | None
    authentication_mechanism: str | None
    action: str
    resource_type: str
    resource_id: str
    capability_id: str
    policy_version: str | None

    def __post_init__(self) -> None:
        for name in (
            "request_id",
            "action",
            "resource_type",
            "resource_id",
            "capability_id",
        ):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be nonblank text")
        if self.policy_version is not None and not self.policy_version.strip():
            raise ValueError("policy_version must be nonblank when supplied")
        if self.principal_id is not None and not self.principal_id.strip():
            raise ValueError("principal_id must be nonblank when supplied")
        if self.authentication_mechanism is not None and not (
            self.authentication_mechanism.strip()
        ):
            raise ValueError("authentication_mechanism must be nonblank when supplied")


@dataclass(frozen=True, slots=True)
class AuthorizationDecision:
    decision_id: str
    outcome: AuthorizationOutcome
    reason_code: str
    message: str
    policy_version: str


class AuthorizationPort(Protocol):
    def authorize(self, request: AuthorizationRequest) -> AuthorizationDecision: ...


class DenyAllAuthorization:
    """Default policy until authenticated identity and scoped grants exist."""

    def authorize(self, request: AuthorizationRequest) -> AuthorizationDecision:
        return AuthorizationDecision(
            f"deny-all:{request.request_id}",
            AuthorizationOutcome.DENY,
            "AUTHENTICATED_PRINCIPAL_REQUIRED",
            "Protected Professor execution is disabled because no authenticated "
            "principal and authorization policy are configured.",
            request.policy_version or "deny-all-v1",
        )
