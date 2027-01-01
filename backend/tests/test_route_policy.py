import unittest
from decimal import Decimal

from pharma_expert.application.route_policy import (
    RouteDefinition,
    RoutePolicy,
    RouteRiskLevel,
    RouteSelectionStatus,
    select_route,
)


def policy(**overrides):
    values = {
        "policy_id": "policy:scientific-review",
        "operation": "review",
        "minimum_quality": Decimal("0.80"),
        "maximum_risk": RouteRiskLevel.MODERATE,
        "maximum_cost": Decimal("0.50"),
        "maximum_latency_ms": 5000,
        "timeout_ms": 3000,
        "max_attempts": 2,
        "concurrency_limit": 3,
        "retryable_error_codes": ("timeout",),
        "cancellation_required": True,
    }
    values.update(overrides)
    return RoutePolicy(**values)


def route(
    route_id: str,
    *,
    cost: str,
    quality: str = "0.90",
    latency: int = 1000,
    enabled: bool = True,
    risk: RouteRiskLevel = RouteRiskLevel.LOW,
    idempotent: bool = True,
    cancellation: bool = True,
    retryable_codes: tuple[str, ...] = ("timeout",),
) -> RouteDefinition:
    return RouteDefinition(
        route_id,
        f"tool:{route_id}",
        "1.0",
        ("review",),
        Decimal(quality),
        risk,
        Decimal(cost),
        latency,
        enabled,
        idempotent,
        cancellation,
        retryable_codes,
    )


class RoutePolicyTests(unittest.TestCase):
    def test_selects_least_cost_eligible_route_deterministically(self):
        routes = (
            route("route-expensive", cost="0.40", latency=900),
            route("route-best", cost="0.20", latency=1200),
            route("route-middle", cost="0.30", latency=500),
        )
        result = select_route(policy(), routes)
        self.assertEqual(result.status, RouteSelectionStatus.SELECTED)
        self.assertEqual(result.selected_route.route_id, "route-best")
        self.assertEqual(
            result.eligible_route_ids,
            ("route-best", "route-middle", "route-expensive"),
        )
        self.assertEqual(result.policy_id, "policy:scientific-review")

    def test_filters_ineligible_routes_before_cost_ranking(self):
        routes = (
            route("cheap-low-quality", cost="0.01", quality="0.40"),
            route("cheap-disabled", cost="0.02", enabled=False),
            route("eligible", cost="0.20"),
        )
        result = select_route(policy(), routes)
        self.assertEqual(result.selected_route.route_id, "eligible")
        self.assertEqual(len(result.rejections), 2)

    def test_equal_cost_uses_latency_then_route_id(self):
        routes = (
            route("route-z", cost="0.20", latency=1000),
            route("route-b", cost="0.20", latency=900),
            route("route-a", cost="0.20", latency=900),
        )
        result = select_route(policy(), routes)
        self.assertEqual(result.selected_route.route_id, "route-a")

    def test_retry_policy_requires_idempotence_and_declared_retry_codes(self):
        routes = (
            route("not-idempotent", cost="0.10", idempotent=False),
            route("missing-retry-code", cost="0.20", retryable_codes=()),
        )
        result = select_route(policy(), routes)
        self.assertEqual(result.status, RouteSelectionStatus.NO_ELIGIBLE_ROUTE)
        self.assertIsNone(result.selected_route)
        self.assertTrue(all(item.reasons for item in result.rejections))

    def test_cancellation_requirement_filters_routes_without_support(self):
        result = select_route(
            policy(),
            (route("no-cancel", cost="0.10", cancellation=False),),
        )
        self.assertEqual(result.status, RouteSelectionStatus.NO_ELIGIBLE_ROUTE)
        self.assertIn(
            "route does not support required cancellation", result.rejections[0].reasons
        )

    def test_no_eligible_route_is_explicit_and_has_no_selected_route(self):
        result = select_route(
            policy(maximum_cost=Decimal("0.01")),
            (route("too-expensive", cost="0.10"),),
        )
        self.assertEqual(result.status, RouteSelectionStatus.NO_ELIGIBLE_ROUTE)
        self.assertIsNone(result.selected_route)
        self.assertEqual(result.eligible_route_ids, ())

    def test_duplicate_route_ids_are_rejected(self):
        duplicate = route("same", cost="0.10")
        with self.assertRaises(ValueError):
            select_route(policy(), (duplicate, duplicate))

    def test_external_routes_are_disabled_by_default(self):
        candidate = RouteDefinition(
            "external:model-x",
            "provider:model-x",
            "2027-01",
            ("review",),
            Decimal("0.95"),
            RouteRiskLevel.LOW,
            Decimal("0.10"),
            500,
        )
        result = select_route(policy(), (candidate,))
        self.assertEqual(result.status, RouteSelectionStatus.NO_ELIGIBLE_ROUTE)
        self.assertIn("route is disabled", result.rejections[0].reasons)


if __name__ == "__main__":
    unittest.main()
