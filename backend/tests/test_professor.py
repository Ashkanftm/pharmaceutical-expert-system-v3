import json
import unittest
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from decimal import Decimal

from fastapi import Request, Response
from fastapi.testclient import TestClient

from pharma_expert.application import (
    CapabilityNotExecutableError,
    CapabilityOperationNotSupportedError,
    Professor,
    ProfessorCommand,
    ProfessorDataClass,
    ProtectedDataOperationDeniedError,
    TaskNode,
    TaskPlanRequest,
)
from pharma_expert.application.authorization import (
    AuthorizationDecision,
    AuthorizationOutcome,
)
from pharma_expert.application.evidence_integrity import (
    EvidenceIntegrityStatus,
    review_claim_evidence_integrity,
)
from pharma_expert.composition import compose_professor
from pharma_expert.domain.capabilities import (
    CapabilityDefinition,
    CapabilityRegistry,
    CapabilityState,
)
from pharma_expert.domain.models import (
    Claim,
    Evidence,
    EvidenceClaimRelationship,
    EvidenceConflict,
    EvidenceKind,
    EvidenceRelationshipType,
    EvidenceStatus,
    Provenance,
)
from pharma_expert.domain.scientific_records import (
    RecordKind,
    RecordNature,
    ScientificRecord,
    SourceMetadata,
)
from pharma_expert.infrastructure.scientific_record_codec import (
    encode_scientific_record,
)
from pharma_expert.integrations import ingest_local_text


class AllowTestAuthorization:
    """Explicit test-only authorization double; never used by runtime composition."""

    def __init__(self):
        self.requests = []

    def authorize(self, request):
        self.requests.append(request)
        return AuthorizationDecision(
            f"test-permit:{request.request_id}",
            AuthorizationOutcome.PERMIT,
            "TEST_AUTHORIZED",
            "Authorized by test double.",
            "test-policy-v1",
        )


def sample_record() -> ScientificRecord:
    return ScientificRecord(
        "experiment:professor-test",
        RecordKind.EXPERIMENT,
        "1",
        RecordNature.OBSERVED,
        SourceMetadata("synthetic", "professor-test", "1", "Synthetic fixture"),
        values=(("yield", Decimal("98.5")),),
    )


class ProfessorExecutionTests(unittest.TestCase):
    def test_registry_is_deterministic_and_rejects_duplicate_versions(self):
        first = CapabilityDefinition(
            "capability_a",
            "1.0",
            "A",
            "A capability",
            CapabilityState.AVAILABLE,
            ("run",),
        )
        second = CapabilityDefinition(
            "capability_b",
            "1.0",
            "B",
            "B capability",
            CapabilityState.PLANNED,
            ("run",),
        )
        registry = CapabilityRegistry((second, first))
        self.assertEqual(
            tuple(item.capability_id for item in registry.list()),
            ("capability_a", "capability_b"),
        )
        with self.assertRaises(ValueError):
            CapabilityRegistry((first, first))

        newer = CapabilityDefinition(
            "capability_a",
            "2.0",
            "A v2",
            "A newer capability",
            CapabilityState.AVAILABLE,
            ("run",),
        )
        with self.assertRaises(ValueError):
            CapabilityRegistry((first, newer))

    def test_executes_only_registered_capability_handler(self):
        definition = CapabilityDefinition(
            "echo",
            "1.0",
            "Echo",
            "Test capability",
            CapabilityState.AVAILABLE,
            ("run",),
        )
        professor = Professor(
            CapabilityRegistry((definition,)),
            {"echo": lambda payload: payload["value"]},
        )
        payload = {"value": "result"}
        command = ProfessorCommand(
            "cmd-1", "echo", "run", payload, ProfessorDataClass.GENERAL_SCIENTIFIC
        )
        payload["value"] = "changed"
        result = professor.execute(command)
        self.assertEqual(result.status, "completed")
        self.assertEqual(result.result, "result")
        self.assertEqual(result.capability_version, "1.0")

    def test_gated_capability_cannot_execute_even_with_a_handler(self):
        definition = CapabilityDefinition(
            "clinical",
            "1.0",
            "Clinical",
            "Gated capability",
            CapabilityState.GATED,
            ("generate",),
            requires_professional_review=True,
            clinical_output=True,
        )
        professor = Professor(
            CapabilityRegistry((definition,)),
            {"clinical": lambda payload: payload},
        )
        with self.assertRaises(CapabilityNotExecutableError):
            professor.execute(
                ProfessorCommand(
                    "cmd-2",
                    "clinical",
                    "generate",
                    {},
                    ProfessorDataClass.GENERAL_SCIENTIFIC,
                )
            )

    def test_patient_data_is_denied_by_default(self):
        professor = compose_professor()
        with self.assertRaises(ProtectedDataOperationDeniedError):
            professor.execute(
                ProfessorCommand(
                    "cmd-3",
                    "scientific_record_completeness_review",
                    "review",
                    {"record": sample_record(), "required_inputs": ("yield",)},
                    ProfessorDataClass.PATIENT,
                )
            )

    def test_unsupported_operation_is_rejected(self):
        with self.assertRaises(CapabilityOperationNotSupportedError):
            compose_professor().execute(
                ProfessorCommand(
                    "cmd-4",
                    "scientific_record_completeness_review",
                    "recommend",
                    {},
                    ProfessorDataClass.GENERAL_SCIENTIFIC,
                )
            )

    def test_default_professor_runs_real_structural_review(self):
        result = compose_professor().execute(
            ProfessorCommand(
                "cmd-5",
                "scientific_record_completeness_review",
                "review",
                {"record": sample_record(), "required_inputs": ("yield", "assay")},
                ProfessorDataClass.GENERAL_SCIENTIFIC,
            )
        )
        self.assertEqual(result.result["record_id"], "experiment:professor-test")
        self.assertEqual(result.result["missing_inputs"], ["assay"])
        self.assertFalse(result.result["complete"])
        self.assertIn(
            "does not establish scientific validity", result.result["limitation"]
        )

    def test_http_capability_discovery_and_execution(self):
        from pharma_expert.api.app import create_app

        client = TestClient(create_app(authorization_port=AllowTestAuthorization()))
        listed = client.get("/api/v1/professor/capabilities")
        self.assertEqual(listed.status_code, 200)
        capabilities = listed.json()["capabilities"]
        self.assertEqual(
            next(
                item["state"]
                for item in capabilities
                if item["capability_id"] == "clinical_recommendation_generation"
            ),
            "gated",
        )
        encoded = json.loads(encode_scientific_record(sample_record()))
        response = client.post(
            "/api/v1/professor/execute",
            json={
                "command_id": "http-command-1",
                "capability_id": "scientific_record_completeness_review",
                "operation": "review",
                "data_class": "general_scientific",
                "payload": {"record": encoded, "required_inputs": ["yield"]},
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["result"]["record_id"], "experiment:professor-test"
        )

    def test_http_execution_forwards_authenticated_request_context(self):
        from pharma_expert.api.app import create_app

        authorization = AllowTestAuthorization()
        app = create_app(authorization_port=authorization)

        @app.middleware("http")
        async def attach_authenticated_context(
            request: Request,
            call_next: Callable[[Request], Awaitable[Response]],
        ) -> Response:
            request.state.principal_id = "principal:test-user"
            request.state.authentication_mechanism = "test-authentication"
            return await call_next(request)

        client = TestClient(app)
        encoded = json.loads(encode_scientific_record(sample_record()))
        response = client.post(
            "/api/v1/professor/execute",
            json={
                "command_id": "http-auth-context-1",
                "capability_id": "scientific_record_completeness_review",
                "operation": "review",
                "data_class": "general_scientific",
                "payload": {"record": encoded, "required_inputs": ["yield"]},
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(authorization.requests), 1)
        self.assertEqual(authorization.requests[0].principal_id, "principal:test-user")
        self.assertEqual(
            authorization.requests[0].authentication_mechanism,
            "test-authentication",
        )

    def test_planner_orders_tasks_and_preserves_independent_ready_work(self):
        request = TaskPlanRequest(
            "plan-1",
            "Review evidence and prepare a clinical workflow plan.",
            (
                TaskNode(
                    "z-independent",
                    "Independent review",
                    "scientific_record_completeness_review",
                    "review",
                    (),
                    (),
                    (),
                    ("required fields checked",),
                    "Stop on invalid record",
                ),
                TaskNode(
                    "b-clinical",
                    "Generate clinical recommendation",
                    "clinical_recommendation_generation",
                    "generate",
                    (),
                    (),
                    (),
                    ("professional review",),
                    "Stop until safeguards are verified",
                ),
                TaskNode(
                    "c-followup",
                    "Prepare downstream task",
                    "scientific_record_completeness_review",
                    "review",
                    ("b-clinical",),
                    (),
                    (),
                    ("dependency complete",),
                    "Stop if prerequisite is blocked",
                ),
                TaskNode(
                    "a-review",
                    "Review scientific record",
                    "scientific_record_completeness_review",
                    "review",
                    (),
                    (),
                    (),
                    ("required fields checked",),
                    "Stop on invalid record",
                ),
            ),
        )
        plan = compose_professor().plan(request)
        self.assertEqual(plan.status, "partially_blocked")
        self.assertEqual(
            tuple(item.task.task_id for item in plan.ordered_tasks),
            ("a-review", "b-clinical", "c-followup", "z-independent"),
        )
        states = {
            item.task.task_id: item.readiness.value for item in plan.ordered_tasks
        }
        self.assertEqual(states["a-review"], "ready")
        self.assertEqual(states["z-independent"], "ready")
        self.assertEqual(states["b-clinical"], "blocked")
        self.assertEqual(states["c-followup"], "blocked")

    def test_planner_rejects_unknown_dependencies_and_cycles(self):
        professor = compose_professor()
        missing = TaskNode(
            "a",
            "Review",
            "scientific_record_completeness_review",
            "review",
            ("missing",),
            (),
            (),
            ("check",),
            "Stop if invalid",
        )
        with self.assertRaises(ValueError):
            professor.plan(TaskPlanRequest("plan-2", "Missing dependency", (missing,)))
        first = TaskNode(
            "a",
            "First",
            "scientific_record_completeness_review",
            "review",
            ("b",),
            (),
            (),
            ("check",),
            "Stop if invalid",
        )
        second = TaskNode(
            "b",
            "Second",
            "scientific_record_completeness_review",
            "review",
            ("a",),
            (),
            (),
            ("check",),
            "Stop if invalid",
        )
        with self.assertRaises(ValueError):
            professor.plan(TaskPlanRequest("plan-3", "Cycle", (first, second)))

    def test_planner_enforces_maximum_dependency_depth(self):
        tasks = []
        for index in range(21):
            dependency = () if index == 0 else (f"task-{index - 1}",)
            tasks.append(
                TaskNode(
                    f"task-{index}",
                    "Review a scientific record",
                    "scientific_record_completeness_review",
                    "review",
                    dependency,
                    (),
                    (),
                    ("required inputs checked",),
                    "Stop on invalid record",
                )
            )
        with self.assertRaises(ValueError):
            compose_professor().plan(
                TaskPlanRequest("plan-depth", "Bounded plan", tuple(tasks))
            )

    def test_professor_executes_task_dag_and_blocks_only_failed_dependents(self):
        def fail_handler(payload):
            raise RuntimeError("synthetic handler failure")

        definitions = (
            CapabilityDefinition(
                "echo",
                "1.0",
                "Echo",
                "Return a supplied value.",
                CapabilityState.AVAILABLE,
                ("run",),
            ),
            CapabilityDefinition(
                "fail",
                "1.0",
                "Failure fixture",
                "Raise a controlled failure.",
                CapabilityState.AVAILABLE,
                ("run",),
            ),
        )
        professor = Professor(
            CapabilityRegistry(definitions),
            {
                "echo": lambda payload: payload["value"],
                "fail": fail_handler,
            },
        )
        tasks = (
            TaskNode(
                "a-success",
                "Complete the first task",
                "echo",
                "run",
                (),
                (),
                ("a-result",),
                ("handler returns",),
                "Stop on handler failure",
            ),
            TaskNode(
                "b-failure",
                "Run the controlled failing task",
                "fail",
                "run",
                ("a-success",),
                ("a-result",),
                ("b-result",),
                ("handler completes",),
                "Stop on handler failure",
            ),
            TaskNode(
                "c-independent",
                "Complete an independent task",
                "echo",
                "run",
                (),
                (),
                ("c-result",),
                ("handler returns",),
                "Stop on handler failure",
            ),
            TaskNode(
                "d-dependent",
                "Do not run after failed prerequisite",
                "echo",
                "run",
                ("b-failure",),
                ("b-result",),
                ("d-result",),
                ("prerequisite completed",),
                "Stop when prerequisite fails",
            ),
        )
        plan = professor.plan(
            TaskPlanRequest("plan-exec-1", "Execute a bounded task DAG", tasks)
        )
        report = professor.execute_plan(
            plan,
            {
                "a-success": {"value": "A"},
                "b-failure": {},
                "c-independent": {"value": "C"},
                "d-dependent": {"value": "D"},
            },
            ProfessorDataClass.SYNTHETIC,
        )
        self.assertEqual(report.status.value, "partial")
        self.assertFalse(report.acceptance_checks_evaluated)
        results = {item.task_id: item for item in report.items}
        self.assertEqual(results["a-success"].status.value, "executed")
        self.assertEqual(results["a-success"].response.result, "A")
        self.assertEqual(results["b-failure"].status.value, "failed")
        self.assertEqual(results["b-failure"].error_code, "HANDLER_FAILURE")
        self.assertEqual(results["c-independent"].status.value, "executed")
        self.assertEqual(results["c-independent"].response.result, "C")
        self.assertEqual(results["d-dependent"].status.value, "blocked")
        self.assertEqual(results["d-dependent"].error_code, "DEPENDENCY_NOT_EXECUTED")

    def test_professor_task_execution_rejects_missing_or_unknown_payloads(self):
        professor = compose_professor()
        task = TaskNode(
            "review",
            "Review a scientific record",
            "scientific_record_completeness_review",
            "review",
            (),
            (),
            (),
            ("required fields checked",),
            "Stop if record invalid",
        )
        plan = professor.plan(
            TaskPlanRequest("plan-payloads", "Review one record", (task,))
        )
        with self.assertRaises(ValueError):
            professor.execute_plan(plan, {}, ProfessorDataClass.SYNTHETIC)
        with self.assertRaises(ValueError):
            professor.execute_plan(
                plan,
                {"review": {}, "unknown": {}},
                ProfessorDataClass.SYNTHETIC,
            )

    def test_http_planner_returns_blocked_reason_without_execution(self):
        from pharma_expert.api.app import create_app

        response = TestClient(
            create_app(authorization_port=AllowTestAuthorization())
        ).post(
            "/api/v1/professor/plan",
            json={
                "request_id": "plan-http-1",
                "objective": "Plan a gated clinical task.",
                "tasks": [
                    {
                        "task_id": "clinical",
                        "objective": "Generate clinical recommendation",
                        "capability_id": "clinical_recommendation_generation",
                        "operation": "generate",
                        "stop_condition": "Stop until safeguards are verified",
                    }
                ],
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "blocked")
        self.assertEqual(response.json()["tasks"][0]["readiness"], "blocked")

    def test_professor_retrieves_registered_local_source_candidates(self):
        from pharma_expert.api.app import create_app

        application = create_app(authorization_port=AllowTestAuthorization())
        application.state.source_registry.register(
            ingest_local_text(
                source_id="resource:professor-1",
                version="1",
                acquired_at="2026-12-30T10:00:00Z",
                content=b"Paracetamol is used for pain and fever.",
                declared_source_class="scientific",
            )
        )
        response = TestClient(application).post(
            "/api/v1/professor/execute",
            json={
                "command_id": "source-search-1",
                "capability_id": "local_source_candidate_retrieval",
                "operation": "search",
                "data_class": "general_scientific",
                "payload": {
                    "source_id": "resource:professor-1",
                    "query": "paracetamol fever",
                    "limit": 5,
                },
            },
        )
        self.assertEqual(response.status_code, 200)
        hits = response.json()["result"]["hits"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["source_id"], "resource:professor-1")
        self.assertIn(
            "not evidence qualification", response.json()["result"]["limitation"]
        )

    def test_evidence_integrity_report_counts_links_without_scoring_truth(self):
        claim = Claim(
            "claim-1",
            "A bounded test claim.",
            ("evidence-1", "evidence-2"),
            (
                EvidenceClaimRelationship(
                    "evidence-1", "claim-1", EvidenceRelationshipType.SUPPORTS
                ),
                EvidenceClaimRelationship(
                    "evidence-2", "claim-1", EvidenceRelationshipType.CONTRADICTS
                ),
            ),
        )
        provenance = Provenance(
            "Synthetic source",
            "https://example.org/source",
            datetime.now(UTC),
            "page:1",
            "v1",
            "a" * 64,
        )
        evidence = (
            Evidence("evidence-1", EvidenceKind.DOCUMENT, "Support", provenance),
            Evidence("evidence-2", EvidenceKind.DOCUMENT, "Contradiction", provenance),
        )
        report = review_claim_evidence_integrity(
            claim,
            evidence,
            (EvidenceConflict(("evidence-1", "evidence-2"), "Different findings"),),
        )
        self.assertEqual(report.status, EvidenceIntegrityStatus.COMPLETE)
        self.assertEqual(report.supporting_count, 1)
        self.assertEqual(report.contradicting_count, 1)
        self.assertEqual(report.available_evidence_count, 2)
        self.assertTrue(report.provenance_complete)
        self.assertEqual(len(report.invalid_conflicts), 0)
        self.assertIn("does not determine scientific truth", report.limitations[1])

    def test_evidence_integrity_flags_missing_retracted_and_unlinked_conflict(self):
        claim = Claim(
            "claim-2",
            "A claim with incomplete evidence.",
            ("evidence-current", "evidence-missing", "evidence-retracted"),
            (
                EvidenceClaimRelationship(
                    "evidence-current", "claim-2", EvidenceRelationshipType.SUPPORTS
                ),
                EvidenceClaimRelationship(
                    "evidence-missing", "claim-2", EvidenceRelationshipType.QUALIFIES
                ),
                EvidenceClaimRelationship(
                    "evidence-retracted",
                    "claim-2",
                    EvidenceRelationshipType.CONTRADICTS,
                ),
            ),
        )
        provenance = Provenance(
            "Source",
            "https://example.org/source",
            datetime.now(UTC),
        )
        evidence = (
            Evidence("evidence-current", EvidenceKind.DOCUMENT, "Current", provenance),
            Evidence(
                "evidence-retracted",
                EvidenceKind.DOCUMENT,
                "Retracted",
                provenance,
                status=EvidenceStatus.RETRACTED,
            ),
        )
        report = review_claim_evidence_integrity(
            claim,
            evidence,
            (EvidenceConflict(("evidence-current", "unlinked"), "Invalid conflict"),),
        )
        self.assertEqual(report.status, EvidenceIntegrityStatus.INCOMPLETE)
        self.assertEqual(report.missing_evidence_ids, ("evidence-missing",))
        self.assertEqual(report.inactive_evidence_ids, ("evidence-retracted",))
        self.assertEqual(len(report.invalid_conflicts), 1)
        self.assertEqual(len(report.provenance_gaps), 2)
        self.assertFalse(report.provenance_complete)

    def test_professor_api_executes_evidence_integrity_review(self):
        from pharma_expert.api.app import create_app

        response = TestClient(
            create_app(authorization_port=AllowTestAuthorization())
        ).post(
            "/api/v1/professor/execute",
            json={
                "command_id": "evidence-review-1",
                "capability_id": "evidence_claim_integrity_review",
                "operation": "review",
                "data_class": "general_scientific",
                "payload": {
                    "claim": {
                        "id": "claim-http-1",
                        "statement": "A source-backed claim.",
                        "evidence_ids": ["evidence-http-1"],
                        "relationships": [
                            {
                                "evidence_id": "evidence-http-1",
                                "claim_id": "claim-http-1",
                                "relationship": "contextualizes",
                            }
                        ],
                    },
                    "evidence_records": [
                        {
                            "id": "evidence-http-1",
                            "kind": "document",
                            "summary": "A synthetic source statement.",
                            "provenance": {
                                "source_title": "Synthetic fixture",
                                "source_uri": "https://example.org/synthetic",
                                "retrieved_at": "2026-12-30T10:00:00Z",
                                "locator": "page:1",
                                "source_version": "1",
                                "source_digest": "b" * 64,
                            },
                        }
                    ],
                },
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["result"]["status"], "complete")
        self.assertEqual(response.json()["result"]["supporting_count"], 0)
        self.assertEqual(response.json()["result"]["contextualizing_count"], 1)
        self.assertTrue(response.json()["result"]["provenance_complete"])

    def test_professor_api_executes_authorized_task_plan(self):
        from pharma_expert.api.app import create_app

        authorization = AllowTestAuthorization()
        response = TestClient(create_app(authorization_port=authorization)).post(
            "/api/v1/professor/execute-plan",
            json={
                "request_id": "plan-http-1",
                "objective": "Review a synthetic scientific record",
                "data_class": "synthetic",
                "tasks": [
                    {
                        "task_id": "record-review",
                        "objective": "Check required fields",
                        "capability_id": "scientific_record_completeness_review",
                        "operation": "review",
                        "depends_on": [],
                        "input_refs": [],
                        "output_refs": [],
                        "acceptance_checks": ["required fields checked"],
                        "stop_condition": "Stop on invalid record",
                    }
                ],
                "task_payloads": {
                    "record-review": {
                        "record": json.loads(encode_scientific_record(sample_record())),
                        "required_inputs": ["yield"],
                    }
                },
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "executed")
        self.assertFalse(response.json()["acceptance_checks_evaluated"])
        self.assertEqual(response.json()["tasks"][0]["status"], "executed")
        self.assertEqual(
            response.json()["tasks"][0]["capability_id"],
            "scientific_record_completeness_review",
        )
        self.assertEqual(len(authorization.requests), 1)
        self.assertEqual(
            authorization.requests[0].resource_type, "professor_capability"
        )
        self.assertEqual(
            authorization.requests[0].resource_id,
            "scientific_record_completeness_review",
        )
        self.assertEqual(authorization.requests[0].action, "review")
        self.assertIsNone(authorization.requests[0].policy_version)
        self.assertEqual(
            response.json()["authorization_decisions"][0]["policy_version"],
            "test-policy-v1",
        )
        self.assertEqual(
            response.json()["tasks"][0]["acceptance_status"], "not_evaluable"
        )
        self.assertEqual(
            response.json()["tasks"][0]["acceptance_checks"][0]["status"],
            "not_evaluable",
        )

    def test_professor_api_denies_task_plan_without_authorization(self):
        from pharma_expert.api.app import create_app

        response = TestClient(create_app()).post(
            "/api/v1/professor/execute-plan",
            json={
                "request_id": "plan-http-denied",
                "objective": "Attempt protected execution",
                "data_class": "synthetic",
                "tasks": [
                    {
                        "task_id": "review",
                        "objective": "Review a record",
                        "capability_id": "scientific_record_completeness_review",
                        "operation": "review",
                        "stop_condition": "Stop on failure",
                    }
                ],
                "task_payloads": {"review": {}},
            },
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.json()["error"]["code"], "authenticated_principal_required"
        )

    def test_professor_api_denies_execution_without_authorization(self):
        from pharma_expert.api.app import create_app

        response = TestClient(create_app()).post(
            "/api/v1/professor/execute",
            json={
                "command_id": "unauthorized-command",
                "capability_id": "scientific_record_completeness_review",
                "operation": "review",
                "data_class": "synthetic",
                "payload": {},
            },
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.json()["error"]["code"], "authenticated_principal_required"
        )
        self.assertTrue(
            response.json()["error"]["authorization_decision_id"].startswith(
                "deny-all:"
            )
        )

    def test_http_api_rejects_clinical_recommendation_execution(self):
        from pharma_expert.api.app import create_app

        response = TestClient(
            create_app(authorization_port=AllowTestAuthorization())
        ).post(
            "/api/v1/professor/execute",
            json={
                "command_id": "http-command-2",
                "capability_id": "clinical_recommendation_generation",
                "operation": "generate",
                "data_class": "general_scientific",
                "payload": {},
            },
        )
        self.assertEqual(response.status_code, 403)

    def test_task_acceptance_checks_are_evaluated_separately_from_execution(self):
        definition = CapabilityDefinition(
            "acceptance-echo",
            "1.0",
            "Acceptance echo",
            "Return deterministic JSON result data.",
            CapabilityState.AVAILABLE,
            ("run",),
        )
        professor = Professor(
            CapabilityRegistry((definition,)),
            {"acceptance-echo": lambda payload: {"complete": payload["complete"]}},
        )
        task = TaskNode(
            "review",
            "Return a completeness result",
            "acceptance-echo",
            "run",
            (),
            (),
            ("review-result",),
            ("json-pointer:/complete == true",),
            "Stop if the handler fails",
        )
        plan = professor.plan(
            TaskPlanRequest("acceptance-pass", "Check task output", (task,))
        )
        report = professor.execute_plan(
            plan,
            {"review": {"complete": True}},
            ProfessorDataClass.SYNTHETIC,
        )
        self.assertEqual(report.status.value, "executed")
        self.assertTrue(report.acceptance_checks_evaluated)
        self.assertEqual(report.items[0].acceptance_status.value, "passed")
        self.assertEqual(report.items[0].acceptance_checks[0].status.value, "passed")

    def test_failed_acceptance_check_does_not_relabel_handler_execution(self):
        definition = CapabilityDefinition(
            "acceptance-echo",
            "1.0",
            "Acceptance echo",
            "Return deterministic JSON result data.",
            CapabilityState.AVAILABLE,
            ("run",),
        )
        professor = Professor(
            CapabilityRegistry((definition,)),
            {"acceptance-echo": lambda payload: {"complete": payload["complete"]}},
        )
        task = TaskNode(
            "review",
            "Return a completeness result",
            "acceptance-echo",
            "run",
            (),
            (),
            ("review-result",),
            ("json-pointer:/complete == true",),
            "Stop if the handler fails",
        )
        plan = professor.plan(
            TaskPlanRequest("acceptance-fail", "Check task output", (task,))
        )
        report = professor.execute_plan(
            plan,
            {"review": {"complete": False}},
            ProfessorDataClass.SYNTHETIC,
        )
        self.assertEqual(report.status.value, "executed")
        self.assertTrue(report.acceptance_checks_evaluated)
        self.assertEqual(report.items[0].acceptance_status.value, "failed")
        self.assertEqual(report.items[0].status.value, "executed")

    def test_unsupported_acceptance_syntax_remains_not_evaluable(self):
        definition = CapabilityDefinition(
            "acceptance-echo",
            "1.0",
            "Acceptance echo",
            "Return deterministic JSON result data.",
            CapabilityState.AVAILABLE,
            ("run",),
        )
        professor = Professor(
            CapabilityRegistry((definition,)),
            {"acceptance-echo": lambda payload: {"complete": True}},
        )
        task = TaskNode(
            "review",
            "Return a completeness result",
            "acceptance-echo",
            "run",
            (),
            (),
            (),
            ("the output is scientifically valid",),
            "Stop if the handler fails",
        )
        plan = professor.plan(
            TaskPlanRequest("acceptance-unknown", "Check task output", (task,))
        )
        report = professor.execute_plan(
            plan, {"review": {}}, ProfessorDataClass.SYNTHETIC
        )
        self.assertEqual(report.items[0].acceptance_status.value, "not_evaluable")
        self.assertFalse(report.acceptance_checks_evaluated)


    def test_failed_acceptance_blocks_only_dependent_tasks(self):
        definition = CapabilityDefinition(
            "acceptance-echo",
            "1.0",
            "Acceptance echo",
            "Return deterministic JSON result data.",
            CapabilityState.AVAILABLE,
            ("run",),
        )
        professor = Professor(
            CapabilityRegistry((definition,)),
            {"acceptance-echo": lambda payload: {"complete": payload["complete"]}},
        )
        first = TaskNode(
            "first",
            "Produce a result that must pass acceptance",
            "acceptance-echo",
            "run",
            (),
            (),
            ("first-result",),
            ("json-pointer:/complete == true",),
            "Stop if the handler fails",
        )
        dependent = TaskNode(
            "dependent",
            "Consume the accepted first result",
            "acceptance-echo",
            "run",
            ("first",),
            ("first-result",),
            ("dependent-result",),
            (),
            "Stop if prerequisite is not accepted",
        )
        independent = TaskNode(
            "independent",
            "Continue independent work",
            "acceptance-echo",
            "run",
            (),
            (),
            ("independent-result",),
            (),
            "Stop if the handler fails",
        )
        plan = professor.plan(
            TaskPlanRequest(
                "acceptance-dependency",
                "Test acceptance-dependent execution",
                (first, dependent, independent),
            )
        )
        report = professor.execute_plan(
            plan,
            {
                "first": {"complete": False},
                "dependent": {"complete": True},
                "independent": {"complete": True},
            },
            ProfessorDataClass.SYNTHETIC,
        )
        results = {item.task_id: item for item in report.items}
        self.assertEqual(results["first"].status.value, "executed")
        self.assertEqual(results["first"].acceptance_status.value, "failed")
        self.assertEqual(results["dependent"].status.value, "blocked")
        self.assertEqual(
            results["dependent"].error_code, "DEPENDENCY_NOT_ACCEPTED"
        )
        self.assertEqual(results["independent"].status.value, "executed")



if __name__ == "__main__":
    unittest.main()
