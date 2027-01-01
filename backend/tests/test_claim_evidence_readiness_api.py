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


class ClaimEvidenceReadinessApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.source_content = "A registered source statement."
        self.digest = hashlib.sha256(self.source_content.encode("utf-8")).hexdigest()
        self.app = create_app(authorization_port=AllowTestAuthorization())
        source = ingest_local_text(
            source_id="science:readiness-1",
            version="v1",
            acquired_at="2026-12-30T10:00:00Z",
            content=self.source_content.encode("utf-8"),
            declared_source_class="synthetic_test",
        )
        self.app.state.source_registry.register(source)
        self.client = TestClient(self.app)

    def payload(self, source_id: str) -> dict[str, object]:
        return {
            "claim": {
                "id": "claim-1",
                "statement": "A proposition requiring review.",
                "evidence_ids": ["e-1"],
                "relationships": [
                    {
                        "evidence_id": "e-1",
                        "claim_id": "claim-1",
                        "relationship": "supports",
                        "source_locator": "line:1",
                    }
                ],
                "status": "under_review",
            },
            "evidence_records": [
                {
                    "id": "e-1",
                    "kind": "document",
                    "summary": "A synthetic source summary.",
                    "provenance": {
                        "source_title": "Synthetic source",
                        "source_uri": "urn:test:e-1",
                        "retrieved_at": "2026-12-30T10:00:00Z",
                        "locator": "line:1",
                        "source_version": "v1",
                        "source_digest": self.digest,
                    },
                }
            ],
            "source_ids": {"e-1": source_id},
            "conflicts": [],
        }

    def execute(self, command_id: str, source_id: str):
        return self.client.post(
            "/api/v1/professor/execute",
            json={
                "command_id": command_id,
                "capability_id": "claim_evidence_readiness_review",
                "operation": "review",
                "data_class": "synthetic",
                "payload": self.payload(source_id),
            },
        )

    def test_registered_source_returns_needs_review_not_a_claim_outcome(self):
        response = self.execute("readiness-1", "science:readiness-1")
        self.assertEqual(response.status_code, 200)
        result = response.json()["result"]
        self.assertEqual(result["readiness"], "needs_review")
        self.assertIsNone(result["assessment_outcome"])
        self.assertEqual(result["evidence"][0]["qualification_status"], "needs_review")
        self.assertIn(
            "proposition_relevance", result["evidence"][0]["unknown_criteria"]
        )
        self.assertIn("methodology_validity", result["evidence"][0]["unknown_criteria"])
        self.assertIn("source_authenticity", result["evidence"][0]["unknown_criteria"])
        self.assertIn("source_authority", result["evidence"][0]["unknown_criteria"])
        self.assertIn("source_currency", result["evidence"][0]["unknown_criteria"])

    def test_mismatched_registered_source_metadata_blocks_readiness(self):
        cases = (
            ("v2", self.digest, "line:1", False),
            ("v1", "0" * 64, "line:1", False),
            ("v1", self.digest, "line:99", False),
            ("v1", self.digest, "line:1", True),
        )
        for version, digest, locator, withdrawn in cases:
            with self.subTest(version=version, locator=locator, withdrawn=withdrawn):
                if withdrawn:
                    self.app.state.source_registry.withdraw(
                        "science:readiness-1", "v1", reason="withdrawn"
                    )
                payload = self.payload("science:readiness-1")
                provenance = payload["evidence_records"][0]["provenance"]
                provenance["source_version"] = version
                provenance["source_digest"] = digest
                provenance["locator"] = locator
                response = self.client.post(
                    "/api/v1/professor/execute",
                    json={
                        "command_id": f"readiness-binding-{version}-{locator}",
                        "capability_id": "claim_evidence_readiness_review",
                        "operation": "review",
                        "data_class": "synthetic",
                        "payload": payload,
                    },
                )
                self.assertEqual(response.status_code, 200)
                result = response.json()["result"]
                self.assertEqual(result["readiness"], "blocked")
                self.assertEqual(result["unqualified_evidence_ids"], ["e-1"])

    def test_unregistered_source_blocks_claim_assessment_readiness(self):
        response = self.execute("readiness-2", "science:missing")
        self.assertEqual(response.status_code, 200)
        result = response.json()["result"]
        self.assertEqual(result["readiness"], "blocked")
        self.assertEqual(result["unqualified_evidence_ids"], ["e-1"])


if __name__ == "__main__":
    unittest.main()
