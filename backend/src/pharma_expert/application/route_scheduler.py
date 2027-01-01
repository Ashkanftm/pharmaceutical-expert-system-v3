"""Authorized, bounded execution for configured tool routes.

Adapters are injected explicitly. No provider adapter or credential is configured
by this module, and authorization defaults to deny-all.
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from enum import StrEnum
from time import monotonic
from typing import Protocol

from .authorization import (
    AuthorizationDecision,
    AuthorizationOutcome,
    AuthorizationPort,
    AuthorizationRequest,
    DenyAllAuthorization,
)
from .route_policy import RouteDefinition, RoutePolicy, RouteSelection, select_route


class SideEffectState(StrEnum):
    NONE = "none"
    CONFIRMED = "confirmed"
    UNKNOWN = "unknown"


class AttemptStatus(StrEnum):
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    TIMED_OUT = "timed_out"
    CANCELLED = "cancelled"


class ExecutionStatus(StrEnum):
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    DENIED = "denied"
    NO_ELIGIBLE_ROUTE = "no_eligible_route"
    ADAPTER_UNAVAILABLE = "adapter_unavailable"
    TIMED_OUT = "timed_out"
    CANCELLED = "cancelled"


@dataclass(frozen=True, slots=True)
class ToolExecutionContext:
    request_id: str
    route_id: str
    tool_id: str
    tool_version: str
    timeout_ms: int


@dataclass(frozen=True, slots=True)
class ToolExecutionResult:
    value: object
    side_effect: SideEffectState = SideEffectState.CONFIRMED


@dataclass(frozen=True, slots=True)
class ToolAdapterError(Exception):
    code: str
    message: str
    side_effect: SideEffectState = SideEffectState.NONE


class ToolAdapter(Protocol):
    async def execute(
        self, payload: object, context: ToolExecutionContext
    ) -> ToolExecutionResult: ...


@dataclass(frozen=True, slots=True)
class RouteExecutionRequest:
    request_id: str
    principal_id: str | None
    authentication_mechanism: str | None
    capability_id: str
    resource_type: str
    resource_id: str
    payload: object
    policy_version: str | None = None


@dataclass(frozen=True, slots=True)
class RouteAttempt:
    number: int
    status: AttemptStatus
    duration_ms: int
    error_code: str | None
    side_effect: SideEffectState


@dataclass(frozen=True, slots=True)
class RouteExecutionReport:
    request_id: str
    status: ExecutionStatus
    selection: RouteSelection
    authorization: AuthorizationDecision | None
    attempts: tuple[RouteAttempt, ...]
    result: object | None
    side_effect: SideEffectState
    rationale: str


class RouteScheduler:
    """Runs only injected adapters after A-12 authorization permits execution."""

    def __init__(
        self,
        routes: tuple[RouteDefinition, ...],
        adapters: dict[tuple[str, str], ToolAdapter],
        authorization: AuthorizationPort | None = None,
    ) -> None:
        self._routes = routes
        self._adapters = dict(adapters)
        self._authorization = authorization or DenyAllAuthorization()
        self._semaphores: dict[tuple[str, int], asyncio.Semaphore] = {}

    async def execute(
        self, policy: RoutePolicy, request: RouteExecutionRequest
    ) -> RouteExecutionReport:
        selection = select_route(policy, self._routes)
        if selection.selected_route is None:
            return RouteExecutionReport(
                request.request_id,
                ExecutionStatus.NO_ELIGIBLE_ROUTE,
                selection,
                None,
                (),
                None,
                SideEffectState.NONE,
                selection.rationale,
            )
        route = selection.selected_route
        adapter = self._adapters.get((route.tool_id, route.tool_version))
        if adapter is None:
            return RouteExecutionReport(
                request.request_id,
                ExecutionStatus.ADAPTER_UNAVAILABLE,
                selection,
                None,
                (),
                None,
                SideEffectState.NONE,
                "Selected route has no explicitly injected adapter.",
            )

        auth_request = AuthorizationRequest(
            request.request_id,
            request.principal_id,
            request.authentication_mechanism,
            "tool.execute",
            request.resource_type,
            request.resource_id,
            request.capability_id,
            request.policy_version,
        )
        decision = self._authorization.authorize(auth_request)
        if decision.outcome is not AuthorizationOutcome.PERMIT:
            return RouteExecutionReport(
                request.request_id,
                ExecutionStatus.DENIED,
                selection,
                decision,
                (),
                None,
                SideEffectState.NONE,
                decision.message,
            )

        key = (policy.policy_id, policy.concurrency_limit)
        semaphore = self._semaphores.setdefault(
            key, asyncio.Semaphore(policy.concurrency_limit)
        )
        attempts: list[RouteAttempt] = []
        async with semaphore:
            for number in range(1, policy.max_attempts + 1):
                context = ToolExecutionContext(
                    request.request_id,
                    route.route_id,
                    route.tool_id,
                    route.tool_version,
                    policy.timeout_ms,
                )
                started = monotonic()
                try:
                    result = await asyncio.wait_for(
                        adapter.execute(request.payload, context),
                        timeout=policy.timeout_ms / 1000,
                    )
                except TimeoutError:
                    attempts.append(
                        RouteAttempt(
                            number,
                            AttemptStatus.TIMED_OUT,
                            int((monotonic() - started) * 1000),
                            "timeout",
                            SideEffectState.UNKNOWN,
                        )
                    )
                    return RouteExecutionReport(
                        request.request_id,
                        ExecutionStatus.TIMED_OUT,
                        selection,
                        decision,
                        tuple(attempts),
                        None,
                        SideEffectState.UNKNOWN,
                        "Timeout after adapter invocation; side effects are unknown.",
                    )
                except asyncio.CancelledError:
                    attempts.append(
                        RouteAttempt(
                            number,
                            AttemptStatus.CANCELLED,
                            int((monotonic() - started) * 1000),
                            "cancelled",
                            SideEffectState.UNKNOWN,
                        )
                    )
                    return RouteExecutionReport(
                        request.request_id,
                        ExecutionStatus.CANCELLED,
                        selection,
                        decision,
                        tuple(attempts),
                        None,
                        SideEffectState.UNKNOWN,
                        "Cancellation after adapter invocation; side effects are unknown.",
                    )
                except ToolAdapterError as exc:
                    attempts.append(
                        RouteAttempt(
                            number,
                            AttemptStatus.FAILED,
                            int((monotonic() - started) * 1000),
                            exc.code,
                            exc.side_effect,
                        )
                    )
                    retry = (
                        number < policy.max_attempts
                        and route.idempotent
                        and exc.code in policy.retryable_error_codes
                        and exc.side_effect is SideEffectState.NONE
                    )
                    if retry:
                        continue
                    return RouteExecutionReport(
                        request.request_id,
                        ExecutionStatus.FAILED,
                        selection,
                        decision,
                        tuple(attempts),
                        None,
                        exc.side_effect,
                        exc.message,
                    )
                attempts.append(
                    RouteAttempt(
                        number,
                        AttemptStatus.SUCCEEDED,
                        int((monotonic() - started) * 1000),
                        None,
                        result.side_effect,
                    )
                )
                return RouteExecutionReport(
                    request.request_id,
                    ExecutionStatus.SUCCEEDED,
                    selection,
                    decision,
                    tuple(attempts),
                    result.value,
                    result.side_effect,
                    "Adapter returned successfully; scientific validity is not implied.",
                )
        raise RuntimeError("unreachable scheduler state")
