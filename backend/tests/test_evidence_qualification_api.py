import hashlib
import unittest

from fastapi.testclient import TestClient

from pharma_expert.api.app import create_app
from pharma_expert.application.authorization import (
    AuthorizationDecision,
    AuthorizationOutcome,
)
from pharma_expert.integrations import ingest_local_text


class AllowTestAuthorization:
    def authorize(self, request):
        return AuthorizationDecision(
            f"test-permit:{request.request_id}",
            AuthorizationOutcome.PERMIT,
            "TEST_AUTHORIZED",
            "Authorized by test double.",
            "test-policy-v1",
        )


class EvidenceQualificationApiTests(unittest.TestCase):
    def test_api_exposes_conservative_evidence_screening(self):
        source_content = "A synthetic source statement."
        digest = hashlib.sha256(source_content.encode("utf-8")).hexdigest()
        app = create_app(authorization_port=AllowTestAuthorization())
        registered_source = ingest_local_text(
            source_id="science:qualification-1",
            version="v1",
            acquired_at="2026-12-30T10:00:00Z",
            content=source_content.encode("utf-8"),
            declared_source_class="synthetic_test",
        )
        app.state.source_registry.register(registered_source)
        client = TestClient(app)
        capabilities = client.get("/api/v1/professor/capabilities").json()[
            "capabilities"
        ]
        definition = next(
            item
            for item in capabilities
            if item["capability_id"] == "evidence_qualification_screening"
        )
        self.assertEqual(definition["state"], "partial")
        response = client.post(
            "/api/v1/professor/execute",
            json={
                "command_id": "qualification-http-1",
                "capability_id": "evidence_qualification_screening",
                "operation": "qualify",
                "data_class": "synthetic",
                "payload": {
                    "evidence": {
                        "id": "evidence-qualification-1",
                        "kind": "document",
                        "summary": "A synthetic source summary.",
                        "provenance": {
                            "source_title": "Synthetic fixture",
                            "source_uri": "urn:test:qualification",
                            "retrieved_at": "2026-12-30T10:00:00Z",
                            "locator": "line:1",
                            "source_version": "v1",
                            "source_digest": digest,
                        },
                    },
                    "source_id": "science:qualification-1",
                    "proposition": "A proposition requiring review.",
                    "method_id": "synthetic-method-v1",
                    "method_description": "Declared test method.",
                    "limitations": ["Synthetic fixture only."],
                },
            },
        )
        self.assertEqual(response.status_code, 200)
        result = response.json()["result"]
        self.assertEqual(result["status"], "needs_review")
        criteria = {item["criterion_id"]: item for item in result["criteria"]}
        self.assertEqual(criteria["content_digest_consistency"]["status"], "pass")
        self.assertEqual(criteria["source_binding"]["status"], "pass")
        self.assertEqual(criteria["provenance_completeness"]["status"], "pass")
        self.assertEqual(criteria["proposition_relevance"]["status"], "unknown")
        self.assertEqual(criteria["methodology_validity"]["status"], "unknown")
        self.assertIn("policy_version", result)
        self.assertIn("method_version", result)
        self.assertEqual(result["uncertainty"], "not_estimated")
        self.assertEqual(result["provenance"]["source_uri"], "urn:test:qualification")
        self.assertEqual(
            result["provenance"]["registered_source_id"], "science:qualification-1"
        )
        self.assertEqual(result["method"]["method_id"], "synthetic-method-v1")


if __name__ == "__main__":
    unittest.main()
