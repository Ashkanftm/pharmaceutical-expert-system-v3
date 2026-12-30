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
    EvidenceClaimRelationship,
    EvidenceConflict,
    EvidenceKind,
    EvidenceRelationshipType,
    EvidenceStatus,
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
            "claim-1",
            "A research claim requiring review.",
            (
                EvidenceClaimRelationship(
                    "e-1", "claim-1", EvidenceRelationshipType.SUPPORTS
                ),
                EvidenceClaimRelationship(
                    "e-2", "claim-1", EvidenceRelationshipType.CONTRADICTS
                ),
            ),
        )
        self.assertEqual(
            [link.relationship for link in claim.relationships],
            [EvidenceRelationshipType.SUPPORTS, EvidenceRelationshipType.CONTRADICTS],
        )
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
        self.workflow.submit_claim(
            "claim-1",
            "A research claim.",
            (
                EvidenceClaimRelationship(
                    "e-1", "claim-1", EvidenceRelationshipType.SUPPORTS
                ),
            ),
        )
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
            self.workflow.submit_claim(
                "claim-1",
                "Claim",
                (
                    EvidenceClaimRelationship(
                        "missing", "claim-1", EvidenceRelationshipType.SUPPORTS
                    ),
                ),
            )
        self.workflow.submit_claim(
            "claim-1",
            "Claim",
            (
                EvidenceClaimRelationship(
                    "e-1", "claim-1", EvidenceRelationshipType.SUPPORTS
                ),
            ),
        )
        with self.assertRaisesRegex(ValueError, "linked to the claim"):
            self.workflow.assess_claim(
                "claim-1",
                outcome=AssessmentOutcome.SUPPORTED,
                uncertainty=UncertaintyLevel.LOW,
                rationale="A rationale.",
                assessed_evidence_ids=("e-2",),
            )

    def test_retracted_evidence_remains_recorded_but_cannot_be_newly_assessed(
        self,
    ) -> None:
        originally_current = evidence("e-retracted")
        self.workflow.register_evidence(originally_current)
        original_claim = self.workflow.submit_claim(
            "claim-retracted",
            "A claim linked before retraction is retained.",
            (
                EvidenceClaimRelationship(
                    "e-retracted",
                    "claim-retracted",
                    EvidenceRelationshipType.SUPPORTS,
                ),
            ),
        )
        prior_assessment = self.workflow.assess_claim(
            original_claim.id,
            outcome=AssessmentOutcome.SUPPORTED,
            uncertainty=UncertaintyLevel.LOW,
            rationale="Assessment recorded before the source retraction.",
            assessed_evidence_ids=("e-retracted",),
        )
        withdrawn = self.workflow.retract_evidence("e-retracted")
        with self.assertRaisesRegex(ValueError, "retracted evidence"):
            self.workflow.submit_assessment(
                "claim-retracted",
                outcome=AssessmentOutcome.SUPPORTED,
                uncertainty=UncertaintyLevel.LOW,
                rationale="This must not be accepted as active support.",
                assessed_evidence_ids=("e-retracted",),
            )
        with self.assertRaisesRegex(ValueError, "cannot support a new claim"):
            self.workflow.submit_claim(
                "claim-after-retraction",
                "A new claim must not rely on retracted evidence.",
                (
                    EvidenceClaimRelationship(
                        "e-retracted",
                        "claim-after-retraction",
                        EvidenceRelationshipType.SUPPORTS,
                    ),
                ),
            )
        self.assertEqual(self.repository.evidence["e-retracted"], withdrawn)
        self.assertEqual(
            self.workflow.get_claims_for_evidence("e-retracted"), (original_claim,)
        )
        self.assertEqual(
            self.repository.assessments[prior_assessment.id], prior_assessment
        )
        with self.assertRaisesRegex(ValueError, "only non-superseded evidence"):
            self.workflow.retract_evidence("e-retracted")

    def test_superseded_evidence_is_retained_but_cannot_be_newly_linked(self) -> None:
        old = Evidence(
            "e-old",
            EvidenceKind.DOCUMENT,
            "Older synthetic record.",
            Provenance("Test source", "urn:test:e-old", NOW),
            NOW,
        )
        self.workflow.register_evidence(old)
        prior_claim = self.workflow.submit_claim(
            "claim-before-correction",
            "Claim based on the original source.",
            (
                EvidenceClaimRelationship(
                    "e-old",
                    "claim-before-correction",
                    EvidenceRelationshipType.SUPPORTS,
                ),
            ),
        )
        superseding = Evidence(
            "e-new",
            EvidenceKind.DOCUMENT,
            "Newer synthetic record.",
            Provenance(
                "Test source",
                "urn:test:e-old",
                NOW,
                source_version="v2",
            ),
            NOW,
            EvidenceStatus.CORRECTED,
            "e-old",
        )
        superseding = self.workflow.register_evidence(superseding)
        self.assertEqual(
            self.workflow.get_evidence("e-old").status, EvidenceStatus.SUPERSEDED
        )
        self.assertEqual(self.workflow.get_claims_for_evidence("e-old"), (prior_claim,))
        with self.assertRaisesRegex(ValueError, "cannot support a new claim"):
            self.workflow.submit_claim(
                "claim-after-correction",
                "A new claim must not rely on superseded evidence.",
                (
                    EvidenceClaimRelationship(
                        "e-old",
                        "claim-after-correction",
                        EvidenceRelationshipType.SUPPORTS,
                    ),
                ),
            )
        self.workflow.register_evidence(
            Evidence(
                "e-retired",
                EvidenceKind.DOCUMENT,
                "Retained superseded historical record.",
                Provenance("Test source", "urn:test:e-retired", NOW),
                NOW,
                EvidenceStatus.SUPERSEDED,
            )
        )
        with self.assertRaisesRegex(ValueError, "cannot support a new claim"):
            self.workflow.submit_claim(
                "claim-old",
                "Claim must retain historical links only.",
                (
                    EvidenceClaimRelationship(
                        "e-retired",
                        "claim-old",
                        EvidenceRelationshipType.SUPPORTS,
                    ),
                ),
            )
        self.assertEqual(
            self.workflow.get_evidence("e-old").status, EvidenceStatus.SUPERSEDED
        )
        self.assertEqual(
            self.repository.evidence["e-retired"].status, EvidenceStatus.SUPERSEDED
        )

    def test_rejects_duplicate_identifiers(self) -> None:
        with self.assertRaisesRegex(DuplicateRecordError, "already exists"):
            self.workflow.register_evidence(evidence("e-1"))

    def test_corrected_evidence_requires_an_existing_parent_and_corrected_status(
        self,
    ) -> None:
        corrected = Evidence(
            "e-3",
            EvidenceKind.DOCUMENT,
            "Corrected synthetic source record.",
            Provenance("Test source", "urn:test:e-1", NOW, source_version="v2"),
            NOW,
            EvidenceStatus.CORRECTED,
            "e-1",
        )
        self.assertIs(self.workflow.register_evidence(corrected), corrected)
        self.assertIs(self.repository.evidence["e-3"], corrected)

        missing_parent = Evidence(
            "e-missing-parent",
            EvidenceKind.DOCUMENT,
            "Corrected synthetic source record.",
            Provenance("Test source", "urn:test:e-missing-parent", NOW),
            NOW,
            EvidenceStatus.CORRECTED,
            "e-does-not-exist",
        )
        with self.assertRaisesRegex(RecordNotFoundError, "does not exist"):
            self.workflow.register_evidence(missing_parent)


if __name__ == "__main__":
    unittest.main()
