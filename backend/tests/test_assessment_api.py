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
            },
            "recorded_at": "2026-10-27T08:00:00Z",
        }

    def test_complete_json_compatible_workflow(self) -> None:
        evidence = self.api.create_evidence(self.evidence_payload)
        claim = self.api.create_claim(
            {"id": "claim-1", "statement": "A research claim.", "evidence_ids": ["e-1"]}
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
                {"id": "claim-1", "statement": "A claim.", "evidence_ids": "e-1"}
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
