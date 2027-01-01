import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pharma_expert.application import InMemoryAssessmentRepository
from pharma_expert.application.authorization import (
    AuthorizationDecision,
    AuthorizationOutcome,
    AuthorizationRequest,
)
from pharma_expert.composition import (
    compose_local_assessment,
    load_settings,
)
from pharma_expert.infrastructure import SQLiteAssessmentRepository
from pharma_expert.infrastructure.config import ConfigurationError, Settings


class _PermitAllTestAuthorization:
    def authorize(self, request: AuthorizationRequest) -> AuthorizationDecision:
        return AuthorizationDecision(
            f"test-permit:{request.request_id}",
            AuthorizationOutcome.PERMIT,
            "TEST_AUTHORIZATION_PERMIT",
            "Test-only authorization permit.",
            "test-policy-v1",
        )


class CompositionTests(unittest.TestCase):
    def test_composition_runtime_is_injected_into_fastapi_assessment_path(self):
        from fastapi.testclient import TestClient

        from pharma_expert.api.app import create_app

        runtime = compose_local_assessment(None)
        application = create_app(
            runtime, authorization_port=_PermitAllTestAuthorization()
        )
        response = TestClient(application).post(
            "/api/v1/assessments",
            json={
                "evidence": [
                    {
                        "id": "e-1",
                        "kind": "document",
                        "summary": "Source",
                        "provenance": {
                            "source_title": "Source",
                            "source_uri": "https://example.test/source",
                            "retrieved_at": "2026-10-27T08:00:00Z",
                            "locator": "section 1",
                        },
                        "recorded_at": "2026-10-27T08:00:00Z",
                    }
                ],
                "claim": {
                    "id": "c-1",
                    "statement": "Claim",
                    "relationships": [
                        {"evidence_id": "e-1", "relationship": "supports"}
                    ],
                },
                "assessment": {
                    "outcome": "supported",
                    "uncertainty": "low",
                    "rationale": "Scoped",
                    "assessed_evidence_ids": ["e-1"],
                },
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["storage"], "temporary_request_only")
        self.assertEqual(response.json()["claim"]["status"], "under_review")

    def test_selects_temporary_in_memory_repository_by_default(self):
        runtime = compose_local_assessment(None)

        self.assertEqual(runtime.storage_mode, "temporary_request_only")
        self.assertIsInstance(
            runtime.repository_factory(), InMemoryAssessmentRepository
        )

    def test_selects_one_persistent_repository_for_configured_database(self):
        with TemporaryDirectory() as directory:
            runtime = compose_local_assessment(str(Path(directory) / "records.sqlite3"))

            self.assertEqual(runtime.storage_mode, "persistent_local_file")
            first = runtime.repository_factory()
            self.assertIsInstance(first, SQLiteAssessmentRepository)
            self.assertIs(runtime.repository_factory(), first)

    def test_loads_settings_and_preserves_configuration_errors(self):
        self.assertEqual(load_settings({}), Settings())
        with self.assertRaises(ConfigurationError):
            load_settings({"PHARMA_HOST": "0.0.0.0"})


if __name__ == "__main__":
    unittest.main()
