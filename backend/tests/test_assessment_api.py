import unittest
from datetime import UTC, datetime

from pharma_expert.api import AssessmentApi, RequestValidationError
from pharma_expert.api.app import create_app
from pharma_expert.application import AssessmentWorkflow, InMemoryAssessmentRepository
from pharma_expert.application.authorization import (
    AuthorizationDecision,
    AuthorizationOutcome,
    AuthorizationRequest,
)
from pharma_expert.composition import LocalAssessmentRuntime

NOW = datetime(2026, 10, 27, 8, 0, tzinfo=UTC)


class _PermitAllTestAuthorization:
    def authorize(self, request: AuthorizationRequest) -> AuthorizationDecision:
        return AuthorizationDecision(
            f"test-permit:{request.request_id}",
            AuthorizationOutcome.PERMIT,
            "TEST_AUTHORIZATION_PERMIT",
            "Test-only authorization permit.",
            "test-policy-v1",
        )


def _authorized_app(runtime: LocalAssessmentRuntime | None = None):
    return create_app(runtime, authorization_port=_PermitAllTestAuthorization())


class AssessmentApiTests(unittest.TestCase):
    def setUp(self) -> None:
        workflow = AssessmentWorkflow(
            InMemoryAssessmentRepository(),
            clock=lambda: NOW,
            id_factory=lambda: "assessment-1",
        )
        self.api = AssessmentApi(workflow)
        self.evidence_payload = {
            "id": "e-1",
            "kind": "document",
            "summary": "A traceable source summary.",
            "provenance": {
                "source_title": "Source title",
                "source_uri": "https://example.test/source/1",
                "retrieved_at": "2026-10-27T08:00:00Z",
                "locator": "section 2",
                "source_version": "v1",
                "source_digest": "sha256:synthetic",
                "processing_context": "synthetic fixture import",
            },
            "recorded_at": "2026-10-27T08:00:00Z",
        }

    def test_versioned_fastapi_endpoint_and_openapi_schema(self) -> None:
        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app

        client = TestClient(_authorized_app())
        status = client.get("/api/v1/status")
        self.assertEqual(status.status_code, 200)
        self.assertEqual(
            status.json(),
            {
                "api_version": "v1",
                "database_decision": "postgresql_canonical",
                "runtime_storage": "temporary_request_only",
                "postgresql_runtime": "not_configured",
            },
        )
        response = client.post(
            "/api/v1/assessments",
            json={
                "evidence": [self.evidence_payload],
                "claim": {
                    "id": "claim-1",
                    "statement": "A claim.",
                    "relationships": [
                        {"evidence_id": "e-1", "relationship": "supports"}
                    ],
                },
                "assessment": {
                    "outcome": "supported",
                    "uncertainty": "moderate",
                    "rationale": "Scoped rationale.",
                    "assessed_evidence_ids": ["e-1"],
                },
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["claim"]["status"], "under_review")
        self.assertEqual(response.json()["example_status"], "synthetic_non_clinical")
        self.assertEqual(response.json()["substantiation"], "not_validated")
        self.assertEqual(
            response.json()["claim"]["relationships"][0]["relationship"], "supports"
        )
        self.assertIn(
            "/api/v1/assessments", client.get("/openapi.json").json()["paths"]
        )

    def test_assessment_api_is_default_deny_without_authorized_principal(self) -> None:
        from fastapi.testclient import TestClient

        app = create_app()
        client = TestClient(app)
        response = client.post(
            "/api/v1/assessments",
            json={
                "evidence": [self.evidence_payload],
                "claim": {
                    "id": "claim-default-deny",
                    "statement": "A claim.",
                    "relationships": [
                        {"evidence_id": "e-1", "relationship": "supports"}
                    ],
                },
                "assessment": {
                    "outcome": "supported",
                    "uncertainty": "moderate",
                    "rationale": "Scoped rationale.",
                    "assessed_evidence_ids": ["e-1"],
                },
            },
        )
        self.assertEqual(response.status_code, 403)

    def test_status_reports_configured_persistent_storage_without_claiming_postgres(
        self,
    ) -> None:
        from tempfile import TemporaryDirectory

        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app
        from pharma_expert.composition import compose_local_assessment

        with TemporaryDirectory() as directory:
            runtime = compose_local_assessment(f"{directory}/records.sqlite3")
            status = TestClient(_authorized_app(runtime)).get("/api/v1/status")
        self.assertEqual(status.json()["runtime_storage"], "persistent_local_file")
        self.assertEqual(status.json()["postgresql_runtime"], "not_configured")

    def test_versioned_fastapi_rejects_extra_fields(self) -> None:
        from fastapi.testclient import TestClient

        from pharma_expert.api.app import app

        response = TestClient(_authorized_app()).post(
            "/api/v1/assessments", json={"extra": True}
        )
        self.assertEqual(response.status_code, 422)

    def test_assessment_api_maps_duplicate_and_missing_references_to_stable_errors(
        self,
    ) -> None:
        from tempfile import TemporaryDirectory

        from pharma_expert.composition import compose_local_assessment

        with TemporaryDirectory() as directory:
            runtime = compose_local_assessment(f"{directory}/api-records.sqlite3")
            self._assert_assessment_errors(runtime)

    def _assert_assessment_errors(self, runtime) -> None:
        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app

        client = TestClient(_authorized_app(runtime))
        payload = {
            "evidence": [self.evidence_payload],
            "claim": {
                "id": "claim-api-mapping",
                "statement": "A synthetic claim.",
                "relationships": [{"evidence_id": "e-1", "relationship": "supports"}],
            },
            "assessment": {
                "outcome": "supported",
                "uncertainty": "moderate",
                "rationale": "A bounded rationale.",
                "assessed_evidence_ids": ["e-1"],
            },
        }
        self.assertEqual(
            client.post("/api/v1/assessments", json=payload).status_code, 200
        )
        duplicate = client.post(
            "/api/v1/assessments", json=payload, headers={"X-Request-ID": "duplicate:1"}
        )
        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(duplicate.json()["error"]["code"], "conflict")
        self.assertEqual(duplicate.headers["x-request-id"], "duplicate:1")
        self.assertFalse(duplicate.json()["error"]["retryable"])

        missing_payload = {
            **payload,
            "evidence": [{**self.evidence_payload, "id": "e-missing"}],
            "claim": {
                **payload["claim"],
                "id": "claim-missing",
                "relationships": [
                    {"evidence_id": "does-not-exist", "relationship": "supports"}
                ],
            },
        }
        missing = client.post("/api/v1/assessments", json=missing_payload)
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json()["error"]["code"], "not_found")

    def test_fastapi_lifecycle_health_readiness_errors_and_request_ids(self) -> None:
        import json

        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app

        application = _authorized_app()
        with self.assertLogs("pharma_expert.api", level="INFO") as captured:
            with TestClient(application) as client:
                self.assertEqual(client.get("/health/live").json(), {"status": "alive"})
                self.assertEqual(
                    client.get("/health/ready").json(), {"status": "ready"}
                )
                missing = client.get("/missing", headers={"X-Request-ID": "test:123"})
                self.assertEqual(missing.status_code, 404)
                self.assertEqual(missing.headers["x-request-id"], "test:123")
                self.assertEqual(missing.json()["error"]["request_id"], "test:123")
                invalid = client.post("/api/v1/assessments", json={})
                self.assertEqual(invalid.status_code, 422)
                self.assertEqual(
                    invalid.headers["x-request-id"],
                    invalid.json()["error"]["request_id"],
                )
                injected = client.get(
                    "/health/live", headers={"X-Request-ID": "bad\ninjected"}
                )
                self.assertNotEqual(injected.headers["x-request-id"], "bad\ninjected")
        from pharma_expert.infrastructure.logging import JsonFormatter

        records = [
            json.loads(JsonFormatter().format(record))
            for record in captured.records
            if record.name == "pharma_expert.api"
        ]
        self.assertTrue(
            all(
                record["timestamp"] and record["event"] == "http_request"
                for record in records
            )
        )

    def test_internal_error_keeps_request_id_and_hides_exception(self) -> None:
        import json

        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app
        from pharma_expert.infrastructure.logging import JsonFormatter

        application = _authorized_app()

        @application.get("/controlled-failure")
        def controlled_failure() -> None:
            raise RuntimeError("private exception detail")

        client = TestClient(application, raise_server_exceptions=False)
        with self.assertLogs("pharma_expert.api", level="ERROR") as captured:
            response = client.get(
                "/controlled-failure", headers={"X-Request-ID": "review:500"}
            )
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.headers["x-request-id"], "review:500")
        self.assertEqual(
            response.json(),
            {
                "error": {
                    "code": "internal_error",
                    "message": "The request could not be completed.",
                    "request_id": "review:500",
                    "retryable": False,
                    "next_action": "Keep the request ID and inspect the local service logs before retrying.",
                }
            },
        )
        records = [
            json.loads(JsonFormatter().format(record)) for record in captured.records
        ]
        self.assertTrue(
            any(
                record["event"] == "request_failed"
                and record["request_id"] == "review:500"
                and record["method"] == "GET"
                and record["path"] == "/controlled-failure"
                and record["status"] == 500
                and isinstance(record["duration_ms"], (int, float))
                and record["duration_ms"] >= 0
                for record in records
            )
        )
        self.assertNotIn("private exception detail", str(records))

    def test_storage_unavailable_is_a_retryable_dependency_error(self) -> None:
        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app
        from pharma_expert.composition import LocalAssessmentRuntime
        from pharma_expert.infrastructure import StorageUnavailableError

        def unavailable() -> object:
            raise StorageUnavailableError("private storage detail")

        runtime = LocalAssessmentRuntime(unavailable, "persistent_local_file")
        response = TestClient(_authorized_app(runtime)).post(
            "/api/v1/assessments",
            json={
                "evidence": [self.evidence_payload],
                "claim": {
                    "id": "claim-storage",
                    "statement": "A claim.",
                    "relationships": [
                        {"evidence_id": "e-1", "relationship": "supports"}
                    ],
                },
                "assessment": {
                    "outcome": "supported",
                    "uncertainty": "moderate",
                    "rationale": "A rationale.",
                    "assessed_evidence_ids": ["e-1"],
                },
            },
            headers={"X-Request-ID": "storage:503"},
        )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.headers["x-request-id"], "storage:503")
        self.assertEqual(response.json()["error"]["code"], "dependency_unavailable")
        self.assertTrue(response.json()["error"]["retryable"])
        self.assertNotIn("private storage detail", response.text)

    def test_rejects_oversized_request_before_parsing(self) -> None:
        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app

        response = TestClient(_authorized_app()).post(
            "/api/v1/assessments",
            content=b"x" * 1_048_577,
            headers={"content-type": "application/json", "x-request-id": "too-large"},
        )
        self.assertEqual(response.status_code, 413)
        self.assertEqual(response.json()["error"]["code"], "payload_too_large")
        self.assertEqual(response.json()["error"]["request_id"], "too-large")
        self.assertFalse(response.json()["error"]["retryable"])
        self.assertEqual(
            response.json()["error"]["next_action"],
            "Reduce the request body to at most 1 MiB.",
        )

    def test_rejects_streamed_body_when_content_length_is_missing_or_false(
        self,
    ) -> None:
        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app

        def body():
            for _ in range(17):
                yield b"x" * 65_536

        for headers in (
            {"x-request-id": "streamed"},
            {"x-request-id": "false-length", "content-length": "1"},
        ):
            response = TestClient(_authorized_app()).post(
                "/api/v1/assessments", content=body(), headers=headers
            )
            self.assertEqual(response.status_code, 413)
            self.assertEqual(response.json()["error"]["code"], "payload_too_large")

    def test_request_body_middleware_rejects_duplicate_or_malformed_lengths(
        self,
    ) -> None:
        import asyncio

        from pharma_expert.api.app import RequestBodyLimitMiddleware

        async def app(scope, receive, send):
            raise AssertionError("oversized malformed body must be rejected first")

        middleware = RequestBodyLimitMiddleware(app, 1_048_576)
        for headers in (
            [(b"content-length", b"1"), (b"content-length", b"1")],
            [(b"content-length", b"+1")],
        ):
            messages = iter(
                [
                    {
                        "type": "http.request",
                        "body": b"{}",
                        "more_body": False,
                    }
                ]
            )
            sent: list[dict[str, object]] = []

            async def receive() -> dict[str, object]:
                return next(messages)

            async def send(message: dict[str, object]) -> None:
                sent.append(message)

            scope = {
                "type": "http",
                "method": "POST",
                "path": "/api/v1/assessments",
                "headers": headers,
            }
            asyncio.run(middleware(scope, receive, send))
            self.assertEqual(sent[0]["status"], 413)

    def test_untrusted_request_id_is_replaced_with_safe_generated_id(self) -> None:
        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app

        response = TestClient(_authorized_app()).get(
            "/health/live", headers={"X-Request-ID": "bad\ninjected"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertRegex(
            response.headers["x-request-id"], r"\A[A-Za-z0-9._:-]{1,128}\Z"
        )
        self.assertNotEqual(response.headers["x-request-id"], "bad\ninjected")

    def test_complete_json_compatible_workflow(self) -> None:
        evidence = self.api.create_evidence(self.evidence_payload)
        claim = self.api.create_claim(
            {
                "id": "claim-1",
                "statement": "A research claim.",
                "relationships": [{"evidence_id": "e-1", "relationship": "supports"}],
            }
        )
        assessment = self.api.create_assessment(
            "claim-1",
            {
                "outcome": "supported",
                "uncertainty": "moderate",
                "rationale": "The scoped evidence supports this research claim.",
                "assessed_evidence_ids": ["e-1"],
            },
        )

        self.assertEqual(
            evidence["provenance"]["retrieved_at"], "2026-10-27T08:00:00+00:00"
        )
        self.assertEqual(claim["status"], "under_review")
        self.assertEqual(assessment["outcome"], "supported")
        self.assertEqual(evidence["provenance"]["source_version"], "v1")
        self.assertEqual(assessment["updated_at"], "2026-10-27T08:00:00+00:00")

    def test_evidence_correction_status_and_parent_are_preserved(self) -> None:
        from pharma_expert.domain import Evidence, EvidenceKind, Provenance

        self.api._workflow.register_evidence(
            Evidence(
                "e-previous",
                EvidenceKind.DOCUMENT,
                "Previous synthetic source",
                Provenance(
                    "Source",
                    self.evidence_payload["provenance"]["source_uri"],
                    NOW,
                    source_version="v1",
                ),
                NOW,
            )
        )
        corrected = self.api.create_evidence(
            {
                **self.evidence_payload,
                "id": "e-corrected",
                "status": "corrected",
                "supersedes_evidence_id": "e-previous",
                "provenance": {
                    **self.evidence_payload["provenance"],
                    "source_version": "v2",
                },
            }
        )
        self.assertEqual(corrected["status"], "corrected")
        self.assertEqual(corrected["supersedes_evidence_id"], "e-previous")
        records = {item["id"]: item for item in self.api.list_evidence()}
        self.assertEqual(records["e-previous"]["status"], "superseded")
        self.assertEqual(records["e-corrected"]["status"], "corrected")

    def test_claim_source_locator_is_preserved_in_api_response(self) -> None:
        self.api.create_evidence(self.evidence_payload)
        claim = self.api.create_claim(
            {
                "id": "claim-1",
                "statement": "A bounded source-specific claim.",
                "relationships": [
                    {
                        "evidence_id": "e-1",
                        "relationship": "supports",
                        "source_locator": "table 2, row 4",
                    }
                ],
            }
        )
        self.assertEqual(claim["relationships"][0]["source_locator"], "table 2, row 4")

    def test_api_rejects_new_claim_for_retracted_evidence_but_preserves_record(
        self,
    ) -> None:
        self.api.create_evidence(self.evidence_payload)
        self.api._workflow.retract_evidence("e-1")
        with self.assertRaisesRegex(
            RequestValidationError, "cannot support a new claim"
        ):
            self.api.create_claim(
                {
                    "id": "claim-retracted",
                    "statement": "Must not use withdrawn evidence.",
                    "relationships": [
                        {"evidence_id": "e-1", "relationship": "supports"}
                    ],
                }
            )
        self.assertEqual(self.api.list_evidence()[0]["status"], "retracted")

    def test_rejects_invalid_enum_and_unzoned_timestamp(self) -> None:
        invalid_kind = {**self.evidence_payload, "kind": "website"}
        with self.assertRaises(RequestValidationError):
            self.api.create_evidence(invalid_kind)

        invalid_time = {**self.evidence_payload, "recorded_at": "2026-10-27T08:00:00"}
        with self.assertRaisesRegex(RequestValidationError, "timezone"):
            self.api.create_evidence(invalid_time)

    def test_rejects_non_array_evidence_links(self) -> None:
        with self.assertRaisesRegex(RequestValidationError, "must be an array"):
            self.api.create_claim(
                {"id": "claim-1", "statement": "A claim.", "relationships": "e-1"}
            )

    def test_claim_relationship_types_are_required_and_bounded(self) -> None:
        self.api.create_evidence(self.evidence_payload)
        with self.assertRaises(RequestValidationError):
            self.api.create_claim(
                {
                    "id": "claim-1",
                    "statement": "Claim",
                    "relationships": [
                        {"evidence_id": "e-1", "relationship": "invented"}
                    ],
                }
            )

    def test_rejects_blank_evidence_identifier_and_uri_surrounding_whitespace(
        self,
    ) -> None:
        with self.assertRaisesRegex(
            RequestValidationError, "id must be a non-blank string"
        ):
            self.api.create_evidence({**self.evidence_payload, "id": "  "})
        invalid_uri = {
            **self.evidence_payload,
            "provenance": {
                **self.evidence_payload["provenance"],
                "source_uri": " https://example.test/source/1 ",
            },
        }
        with self.assertRaises(RequestValidationError):
            self.api.create_evidence(invalid_uri)


if __name__ == "__main__":
    unittest.main()
