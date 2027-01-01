import asyncio
import unittest
from decimal import Decimal

from pharma_expert.application.authorization import (
    AuthorizationDecision,
    AuthorizationOutcome,
)
from pharma_expert.application.route_policy import (
    RouteDefinition,
    RoutePolicy,
    RouteRiskLevel,
)
from pharma_expert.application.route_scheduler import (
    ExecutionStatus,
    RouteExecutionRequest,
    RouteScheduler,
    SideEffectState,
    ToolAdapterError,
    ToolExecutionResult,
)


def make_policy(**changes):
    values = dict(
        policy_id="scheduler-test",
        operation="run",
        minimum_quality=Decimal("0.8"),
        maximum_risk=RouteRiskLevel.MODERATE,
        maximum_cost=None,
        maximum_latency_ms=None,
        timeout_ms=100,
        max_attempts=2,
        concurrency_limit=1,
        retryable_error_codes=("temporary",),
        cancellation_required=True,
    )
    values.update(changes)
    return RoutePolicy(**values)


def make_route(**changes):
    values = dict(
        route_id="route-local",
        tool_id="fake-tool",
        tool_version="1",
        operations=("run",),
        quality_estimate=Decimal("0.9"),
        risk_level=RouteRiskLevel.LOW,
        cost_estimate=Decimal("0.1"),
        latency_estimate_ms=10,
        enabled=True,
        idempotent=True,
        supports_cancellation=True,
        retryable_error_codes=("temporary",),
    )
    values.update(changes)
    return RouteDefinition(**values)


def request():
    return RouteExecutionRequest(
        "req-1",
        "principal-1",
        "test-auth",
        "capability:test",
        "test-resource",
        "resource-1",
        {"input": 1},
    )


class Permit:
    def authorize(self, req):
        return AuthorizationDecision(
            "decision-1",
            AuthorizationOutcome.PERMIT,
            "TEST_PERMIT",
            "permitted",
            "test-policy-v1",
        )


class FakeAdapter:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0

    async def execute(self, payload, context):
        self.calls += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        if callable(outcome):
            return await outcome()
        return outcome


class RouteSchedulerTests(unittest.IsolatedAsyncioTestCase):
    async def test_default_deny_all_prevents_adapter_invocation(self):
        adapter = FakeAdapter([ToolExecutionResult("ok")])
        scheduler = RouteScheduler((make_route(),), {("fake-tool", "1"): adapter})
        report = await scheduler.execute(make_policy(), request())
        self.assertEqual(report.status, ExecutionStatus.DENIED)
        self.assertEqual(adapter.calls, 0)

    async def test_permitted_execution_retries_only_declared_no_effect_error(self):
        adapter = FakeAdapter(
            [
                ToolAdapterError("temporary", "try again", SideEffectState.NONE),
                ToolExecutionResult({"done": True}),
            ]
        )
        scheduler = RouteScheduler(
            (make_route(),), {("fake-tool", "1"): adapter}, Permit()
        )
        report = await scheduler.execute(make_policy(), request())
        self.assertEqual(report.status, ExecutionStatus.SUCCEEDED)
        self.assertEqual(adapter.calls, 2)
        self.assertEqual(len(report.attempts), 2)

    async def test_confirmed_partial_effect_is_never_retried(self):
        adapter = FakeAdapter(
            [ToolAdapterError("temporary", "partial write", SideEffectState.CONFIRMED)]
        )
        scheduler = RouteScheduler(
            (make_route(),), {("fake-tool", "1"): adapter}, Permit()
        )
        report = await scheduler.execute(make_policy(), request())
        self.assertEqual(report.status, ExecutionStatus.FAILED)
        self.assertEqual(adapter.calls, 1)
        self.assertEqual(report.side_effect, SideEffectState.CONFIRMED)

    async def test_timeout_reports_unknown_side_effect(self):
        async def slow():
            await asyncio.sleep(1)
            return ToolExecutionResult("late")

        adapter = FakeAdapter([slow])
        scheduler = RouteScheduler(
            (make_route(),), {("fake-tool", "1"): adapter}, Permit()
        )
        report = await scheduler.execute(
            make_policy(max_attempts=1, retryable_error_codes=()), request()
        )
        self.assertEqual(report.status, ExecutionStatus.TIMED_OUT)
        self.assertEqual(report.side_effect, SideEffectState.UNKNOWN)

    async def test_missing_adapter_is_explicit(self):
        scheduler = RouteScheduler((make_route(),), {}, Permit())
        report = await scheduler.execute(make_policy(), request())
        self.assertEqual(report.status, ExecutionStatus.ADAPTER_UNAVAILABLE)


if __name__ == "__main__":
    unittest.main()
