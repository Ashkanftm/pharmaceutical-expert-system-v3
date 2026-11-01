import unittest
from datetime import UTC, datetime

from pharma_expert.application import (
    AssessmentWorkflow,
    DuplicateRecordError,
    InMemoryAssessmentRepository,
    RecordNotFoundError,
)
from pharma_expert.domain import (
    AssessmentOutcome,
    AssessmentStatus,
    ClaimStatus,
    Evidence,
    EvidenceConflict,
    EvidenceKind,
    EvidenceClaimRelationship,
    EvidenceRelationshipType,
    Provenance,
    UncertaintyLevel,
)

NOW = datetime(2026, 10, 27, 8, 0, tzinfo=UTC)


def evidence(record_id: str) -> Evidence:
    return Evidence(
        record_id,
        EvidenceKind.DOCUMENT,
        f"Summary for {record_id}",
        Provenance("Test source", f"urn:test:{record_id}", NOW),
        NOW,
    )


class AssessmentWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = InMemoryAssessmentRepository()
        self.workflow = AssessmentWorkflow(
            self.repository, clock=lambda: NOW, id_factory=lambda: "assessment-1"
        )
        self.workflow.register_evidence(evidence("e-1"))
        self.workflow.register_evidence(evidence("e-2"))

    def test_records_evidence_linked_assessment_with_conflict_and_uncertainty(
        self,
    ) -> None:
        claim = self.workflow.submit_claim(
            "claim-1", "A research claim requiring review.",
            (
                EvidenceClaimRelationship("e-1", "claim-1", EvidenceRelationshipType.SUPPORTS),
                EvidenceClaimRelationship("e-2", "claim-1", EvidenceRelationshipType.CONTRADICTS),
            ),
        )
        self.assertEqual([link.relationship for link in claim.relationships], [EvidenceRelationshipType.SUPPORTS, EvidenceRelationshipType.CONTRADICTS])
        conflict = EvidenceConflict(("e-1", "e-2"), "Results disagree.")
        assessment = self.workflow.assess_claim(
            claim.id,
            outcome=AssessmentOutcome.MIXED,
            uncertainty=UncertaintyLevel.HIGH,
            rationale="The linked sources report conflicting results.",
            assessed_evidence_ids=("e-1", "e-2"),
            conflicts=(conflict,),
        )
        self.assertEqual(assessment.status, AssessmentStatus.COMPLETED)
        self.assertEqual(assessment.updated_at, NOW)
        self.assertEqual(assessment.conflicts, (conflict,))
        self.assertIs(self.repository.assessments[assessment.id], assessment)
        self.assertEqual(
            self.repository.claims[claim.id].status, ClaimStatus.UNDER_REVIEW
        )

    def test_insufficient_evidence_is_inconclusive(self) -> None:
        self.workflow.submit_claim("claim-1", "A research claim.", (EvidenceClaimRelationship("e-1", "claim-1", EvidenceRelationshipType.SUPPORTS),))
        assessment = self.workflow.assess_claim(
            "claim-1",
            outcome=AssessmentOutcome.INSUFFICIENT_EVIDENCE,
            uncertainty=UncertaintyLevel.HIGH,
            rationale="Only one limited record is available.",
            assessed_evidence_ids=("e-1",),
        )
        self.assertEqual(assessment.status, AssessmentStatus.INCONCLUSIVE)

    def test_rejects_unknown_or_unlinked_evidence(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least one"):
            self.workflow.submit_claim("empty-claim", "Claim", ())
        with self.assertRaisesRegex(RecordNotFoundError, "missing"):
            self.workflow.submit_claim("claim-1", "Claim", (EvidenceClaimRelationship("missing", "claim-1", EvidenceRelationshipType.SUPPORTS),))
        self.workflow.submit_claim("claim-1", "Claim", (EvidenceClaimRelationship("e-1", "claim-1", EvidenceRelationshipType.SUPPORTS),))
        with self.assertRaisesRegex(ValueError, "linked to the claim"):
            self.workflow.assess_claim(
                "claim-1",
                outcome=AssessmentOutcome.SUPPORTED,
                uncertainty=UncertaintyLevel.LOW,
                rationale="A rationale.",
                assessed_evidence_ids=("e-2",),
            )

    def test_rejects_duplicate_identifiers(self) -> None:
        with self.assertRaisesRegex(DuplicateRecordError, "already exists"):
            self.workflow.register_evidence(evidence("e-1"))


if __name__ == "__main__":
    unittest.main()
