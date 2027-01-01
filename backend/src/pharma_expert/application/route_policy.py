"""Deterministic, configuration-driven route eligibility and selection."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import IntEnum, StrEnum


class RouteRiskLevel(IntEnum):
    LOW = 0
    MODERATE = 1
    HIGH = 2
    CRITICAL = 3


class RouteSelectionStatus(StrEnum):
    SELECTED = "selected"
    NO_ELIGIBLE_ROUTE = "no_eligible_route"


@dataclass(frozen=True, slots=True)
class RoutePolicy:
    policy_id: str
    operation: str
    minimum_quality: Decimal
    maximum_risk: RouteRiskLevel
    maximum_cost: Decimal | None
    maximum_latency_ms: int | None
    timeout_ms: int
    max_attempts: int
    concurrency_limit: int
    retryable_error_codes: tuple[str, ...] = ()
    cancellation_required: bool = False

    def __post_init__(self) -> None:
        for name in ("policy_id", "operation"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be nonblank text")
        if (
            not isinstance(self.minimum_quality, Decimal)
            or not self.minimum_quality.is_finite()
            or not Decimal("0") <= self.minimum_quality <= Decimal("1")
        ):
            raise ValueError("minimum_quality must be a finite Decimal from 0 to 1")
        if not isinstance(self.maximum_risk, RouteRiskLevel):
            raise TypeError("maximum_risk must be a RouteRiskLevel")
        if self.maximum_cost is not None and (
            not isinstance(self.maximum_cost, Decimal)
            or not self.maximum_cost.is_finite()
            or self.maximum_cost < 0
        ):
            raise ValueError("maximum_cost must be a nonnegative finite Decimal")
        if self.maximum_latency_ms is not None and (
            not isinstance(self.maximum_latency_ms, int)
            or isinstance(self.maximum_latency_ms, bool)
            or self.maximum_latency_ms <= 0
        ):
            raise ValueError("maximum_latency_ms must be a positive integer")
        for name in ("timeout_ms", "max_attempts", "concurrency_limit"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if not isinstance(self.retryable_error_codes, tuple):
            raise TypeError("retryable_error_codes must be a tuple")
        if any(
            not isinstance(code, str) or not code.strip()
            for code in self.retryable_error_codes
        ):
            raise ValueError("retryable_error_codes must contain nonblank strings")
        if len(self.retryable_error_codes) != len(set(self.retryable_error_codes)):
            raise ValueError("retryable_error_codes must be unique")
        if self.max_attempts > 1 and not self.retryable_error_codes:
            raise ValueError("multiple attempts require explicit retryable error codes")
        if not isinstance(self.cancellation_required, bool):
            raise TypeError("cancellation_required must be a boolean")


@dataclass(frozen=True, slots=True)
class RouteDefinition:
    route_id: str
    tool_id: str
    tool_version: str
    operations: tuple[str, ...]
    quality_estimate: Decimal
    risk_level: RouteRiskLevel
    cost_estimate: Decimal
    latency_estimate_ms: int
    enabled: bool = False
    idempotent: bool = False
    supports_cancellation: bool = False
    retryable_error_codes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for name in ("route_id", "tool_id", "tool_version"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be nonblank text")
        if not isinstance(self.operations, tuple) or not self.operations:
            raise ValueError("operations must be a nonempty tuple")
        if any(
            not isinstance(item, str) or not item.strip() for item in self.operations
        ):
            raise ValueError("operations must contain nonblank strings")
        if len(self.operations) != len(set(self.operations)):
            raise ValueError("operations must be unique")
        if (
            not isinstance(self.quality_estimate, Decimal)
            or not self.quality_estimate.is_finite()
            or not Decimal("0") <= self.quality_estimate <= Decimal("1")
        ):
            raise ValueError("quality_estimate must be a finite Decimal from 0 to 1")
        if (
            not isinstance(self.cost_estimate, Decimal)
            or not self.cost_estimate.is_finite()
            or self.cost_estimate < 0
        ):
            raise ValueError("cost_estimate must be a nonnegative finite Decimal")
        if (
            not isinstance(self.latency_estimate_ms, int)
            or isinstance(self.latency_estimate_ms, bool)
            or self.latency_estimate_ms <= 0
        ):
            raise ValueError("latency_estimate_ms must be a positive integer")
        if not isinstance(self.risk_level, RouteRiskLevel):
            raise TypeError("risk_level must be a RouteRiskLevel")
        if not isinstance(self.enabled, bool):
            raise TypeError("enabled must be a boolean")
        if not isinstance(self.idempotent, bool):
            raise TypeError("idempotent must be a boolean")
        if not isinstance(self.supports_cancellation, bool):
            raise TypeError("supports_cancellation must be a boolean")
        if not isinstance(self.retryable_error_codes, tuple):
            raise TypeError("retryable_error_codes must be a tuple")
        if any(
            not isinstance(code, str) or not code.strip()
            for code in self.retryable_error_codes
        ):
            raise ValueError("retryable_error_codes must contain nonblank strings")
        if len(self.retryable_error_codes) != len(set(self.retryable_error_codes)):
            raise ValueError("retryable_error_codes must be unique")


@dataclass(frozen=True, slots=True)
class RouteRejection:
    route_id: str
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RouteSelection:
    policy_id: str
    status: RouteSelectionStatus
    selected_route: RouteDefinition | None
    eligible_route_ids: tuple[str, ...]
    rejections: tuple[RouteRejection, ...]
    rationale: str


def select_route(
    policy: RoutePolicy, routes: tuple[RouteDefinition, ...]
) -> RouteSelection:
    """Select the least-cost eligible route with deterministic tie-breaking.

    Quality, risk, cost and latency are configuration estimates, not measured
    provider performance. Disabled routes never become eligible implicitly.
    This function performs no external call, retry, scheduling or side effect.
    """
    if not isinstance(policy, RoutePolicy):
        raise TypeError("policy must be a RoutePolicy")
    if not isinstance(routes, tuple):
        raise TypeError("routes must be a tuple")
    if any(not isinstance(route, RouteDefinition) for route in routes):
        raise TypeError("routes must contain only RouteDefinition values")
    route_ids = tuple(route.route_id for route in routes)
    if len(route_ids) != len(set(route_ids)):
        raise ValueError("route IDs must be unique")

    eligible: list[RouteDefinition] = []
    rejections: list[RouteRejection] = []
    for route in routes:
        reasons: list[str] = []
        if not route.enabled:
            reasons.append("route is disabled")
        if policy.operation not in route.operations:
            reasons.append("operation is not supported")
        if route.quality_estimate < policy.minimum_quality:
            reasons.append("configured quality estimate is below the policy threshold")
        if route.risk_level > policy.maximum_risk:
            reasons.append("route risk exceeds the policy maximum")
        if (
            policy.maximum_cost is not None
            and route.cost_estimate > policy.maximum_cost
        ):
            reasons.append("configured cost estimate exceeds the policy maximum")
        if (
            policy.maximum_latency_ms is not None
            and route.latency_estimate_ms > policy.maximum_latency_ms
        ):
            reasons.append("configured latency estimate exceeds the policy maximum")
        if policy.max_attempts > 1:
            if not route.idempotent:
                reasons.append("multiple attempts require an idempotent operation")
            if not set(policy.retryable_error_codes).issubset(
                route.retryable_error_codes
            ):
                reasons.append(
                    "route does not declare every policy retryable error code"
                )
        if policy.cancellation_required and not route.supports_cancellation:
            reasons.append("route does not support required cancellation")
        if reasons:
            rejections.append(RouteRejection(route.route_id, tuple(reasons)))
        else:
            eligible.append(route)

    ordered = tuple(
        sorted(
            eligible,
            key=lambda route: (
                route.cost_estimate,
                route.latency_estimate_ms,
                route.route_id,
            ),
        )
    )
    if not ordered:
        return RouteSelection(
            policy.policy_id,
            RouteSelectionStatus.NO_ELIGIBLE_ROUTE,
            None,
            (),
            tuple(sorted(rejections, key=lambda item: item.route_id)),
            "No configured enabled route satisfies every policy constraint.",
        )
    selected = ordered[0]
    return RouteSelection(
        policy.policy_id,
        RouteSelectionStatus.SELECTED,
        selected,
        tuple(route.route_id for route in ordered),
        tuple(sorted(rejections, key=lambda item: item.route_id)),
        (
            "Selected the least-cost eligible route; ties are resolved by "
            "configured latency and then stable route ID."
        ),
    )
