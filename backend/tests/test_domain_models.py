import unittest
from datetime import UTC, datetime

from pharma_expert.domain import (
    Assessment,
    AssessmentOutcome,
    AssessmentStatus,
    Claim,
    Evidence,
    EvidenceConflict,
    EvidenceKind,
    EvidenceClaimRelationship,
    EvidenceRelationshipType,
    Provenance,
    UncertaintyLevel,
)

NOW = datetime(2026, 10, 27, 8, 0, tzinfo=UTC)


def provenance() -> Provenance:
    return Provenance(
        "Published source", "https://example.test/source/1", NOW, "section 2"
    )


class DomainModelTests(unittest.TestCase):
    def test_evidence_preserves_explicit_provenance(self) -> None:
        item = Evidence(
            "evidence-1", EvidenceKind.DOCUMENT, "A source record.", provenance(), NOW
        )
        self.assertEqual(item.provenance.locator, "section 2")
        self.assertEqual(item.recorded_at, NOW)

    def test_provenance_rejects_relative_uri_and_naive_timestamp(self) -> None:
        with self.assertRaisesRegex(ValueError, "source_uri"):
            Provenance("Source", "relative/path", NOW)
        with self.assertRaisesRegex(ValueError, "host"):
            Provenance("Source", "https:source-without-host", NOW)
        with self.assertRaisesRegex(ValueError, "timezone"):
            Provenance(
                "Source",
                "urn:source:1",
                datetime(2026, 1, 1, tzinfo=UTC).replace(tzinfo=None),
            )

    def test_provenance_rejects_surrounding_uri_whitespace(self) -> None:
        with self.assertRaisesRegex(ValueError, "surrounding whitespace"):
            Provenance("Source", " https://example.test/source/1 ", NOW)

    def test_claim_rejects_duplicate_evidence_links(self) -> None:
        with self.assertRaisesRegex(ValueError, "duplicates"):
            Claim("claim-1", "A bounded research claim.", ("e-1", "e-1"))

    def test_claim_requires_one_typed_relationship_per_evidence(self) -> None:
        with self.assertRaisesRegex(ValueError, "exactly one typed relationship"):
            Claim("claim-1", "A claim", ("e-1",), ())
        with self.assertRaisesRegex(ValueError, "exactly one typed relationship"):
            Claim("claim-1", "A claim", ("e-1",), (EvidenceClaimRelationship("e-2", "claim-1", EvidenceRelationshipType.SUPPORTS),))

    def test_final_assessment_requires_explicit_findings(self) -> None:
        with self.assertRaisesRegex(ValueError, "requires outcome"):
            Assessment("assessment-1", "claim-1", status=AssessmentStatus.COMPLETED)

    def test_conflict_must_reference_assessed_evidence(self) -> None:
        conflict = EvidenceConflict(
            ("e-1", "e-2"), "The sources report different results."
        )
        with self.assertRaisesRegex(ValueError, "assessed evidence"):
            Assessment(
                "assessment-1",
                "claim-1",
                AssessmentStatus.COMPLETED,
                AssessmentOutcome.MIXED,
                UncertaintyLevel.HIGH,
                "Available records conflict.",
                ("e-1",),
                (conflict,),
                NOW,
            )


if __name__ == "__main__":
    unittest.main()
