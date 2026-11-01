import unittest
from datetime import UTC, datetime

from pharma_expert.api import AssessmentApi, RequestValidationError
from pharma_expert.application import AssessmentWorkflow, InMemoryAssessmentRepository

NOW = datetime(2026, 10, 27, 8, 0, tzinfo=UTC)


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

        from pharma_expert.api.app import app

        client = TestClient(app)
        status = client.get("/api/v1/status")
        self.assertEqual(status.status_code, 200)
        self.assertEqual(
            status.json(),
            {
                "api_version": "v1",
                "database_decision": "postgresql_canonical",
                "runtime_storage": "sqlite_or_memory",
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
                    "relationships": [{"evidence_id": "e-1", "relationship": "supports"}],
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
        self.assertEqual(response.json()["claim"]["relationships"][0]["relationship"], "supports")
        self.assertIn(
            "/api/v1/assessments", client.get("/openapi.json").json()["paths"]
        )

    def test_versioned_fastapi_rejects_extra_fields(self) -> None:
        from fastapi.testclient import TestClient

        from pharma_expert.api.app import app

        response = TestClient(app).post("/api/v1/assessments", json={"extra": True})
        self.assertEqual(response.status_code, 422)

    def test_fastapi_lifecycle_health_readiness_errors_and_request_ids(self) -> None:
        import json

        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app

        application = create_app()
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

        application = create_app()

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

    def test_untrusted_request_id_is_replaced_with_safe_generated_id(self) -> None:
        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app

        response = TestClient(create_app()).get(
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
            {"id": "claim-1", "statement": "A research claim.", "relationships": [{"evidence_id": "e-1", "relationship": "supports"}]}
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
            self.api.create_claim({"id": "claim-1", "statement": "Claim", "relationships": [{"evidence_id": "e-1", "relationship": "invented"}]})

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
