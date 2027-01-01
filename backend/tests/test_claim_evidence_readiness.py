import hashlib
import unittest
from datetime import UTC, datetime

from pharma_expert.application.claim_evidence_readiness import (
    AssessmentReadinessStatus,
    review_claim_evidence_readiness,
)
from pharma_expert.application.evidence_integrity import review_claim_evidence_integrity
from pharma_expert.application.evidence_qualification import qualify_evidence_candidate
from pharma_expert.domain.models import (
    Claim,
    ClaimStatus,
    Evidence,
    EvidenceClaimRelationship,
    EvidenceConflict,
    EvidenceKind,
    EvidenceRelationshipType,
    EvidenceStatus,
    Provenance,
)


class ClaimEvidenceReadinessTests(unittest.TestCase):
    def make_evidence(self, evidence_id: str = "e-1", version: str = "v1") -> Evidence:
        content = "A registered source statement."
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        return Evidence(
            evidence_id,
            EvidenceKind.DOCUMENT,
            "A source summary.",
            Provenance(
                "Synthetic source",
                f"urn:test:{evidence_id}",
                datetime(2026, 12, 30, tzinfo=UTC),
                "line:1",
                version,
                digest,
            ),
            status=EvidenceStatus.CURRENT,
        )

    def make_claim(self, *evidence_ids: str) -> Claim:
        return Claim(
            "claim-1",
            "A proposition requiring review.",
            tuple(evidence_ids),
            tuple(
                EvidenceClaimRelationship(
                    evidence_id,
                    "claim-1",
                    EvidenceRelationshipType.SUPPORTS,
                    "line:1",
                )
                for evidence_id in evidence_ids
            ),
            ClaimStatus.UNDER_REVIEW,
        )

    def qualified_report(self, evidence: Evidence):
        return qualify_evidence_candidate(
            evidence,
            "A proposition requiring review.",
            trusted_source_id="science:registered",
            trusted_source_digest=evidence.provenance.source_digest,
            trusted_source_status="current",
            trusted_source_locators=("line:1",),
        )

    def test_contextualizing_relationship_is_preserved_and_counted(self):
        evidence = self.make_evidence()
        claim = Claim(
            "claim-1",
            "A proposition requiring review.",
            ("e-1",),
            (
                EvidenceClaimRelationship(
                    "e-1",
                    "claim-1",
                    EvidenceRelationshipType.CONTEXTUALIZES,
                    "line:1",
                ),
            ),
            ClaimStatus.UNDER_REVIEW,
        )
        qualification = qualify_evidence_candidate(evidence, claim.statement)
        report = review_claim_evidence_readiness(claim, (evidence,), (qualification,))
        self.assertEqual(
            report.items[0].relationship, EvidenceRelationshipType.CONTEXTUALIZES
        )
        integrity = review_claim_evidence_integrity(claim, (evidence,))
        self.assertEqual(integrity.contextualizing_count, 1)

    def test_unknown_semantic_criteria_keep_claim_in_needs_review(self):
        evidence = self.make_evidence()
        report = review_claim_evidence_readiness(
            self.make_claim(evidence.id),
            (evidence,),
            (self.qualified_report(evidence),),
            source_ids={evidence.id: "science:registered"},
        )
        self.assertEqual(report.status, AssessmentReadinessStatus.NEEDS_REVIEW)
        self.assertEqual(report.items[0].qualification_status.value, "needs_review")
        self.assertIn("proposition_relevance", report.items[0].unknown_criteria)
        self.assertIn("methodology_validity", report.items[0].unknown_criteria)

    def test_unqualified_evidence_blocks_claim_assessment_readiness(self):
        evidence = self.make_evidence()
        unqualified = qualify_evidence_candidate(
            evidence,
            "A proposition requiring review.",
            trusted_source_id="science:missing",
            trusted_source_status="not_found",
        )
        report = review_claim_evidence_readiness(
            self.make_claim(evidence.id),
            (evidence,),
            (unqualified,),
            source_ids={evidence.id: "science:missing"},
        )
        self.assertEqual(report.status, AssessmentReadinessStatus.BLOCKED)
        self.assertEqual(report.unqualified_evidence_ids, (evidence.id,))

    def test_missing_qualification_report_requires_review(self):
        evidence = self.make_evidence()
        report = review_claim_evidence_readiness(
            self.make_claim(evidence.id), (evidence,), ()
        )
        self.assertEqual(report.status, AssessmentReadinessStatus.NEEDS_REVIEW)
        self.assertEqual(report.missing_qualification_ids, (evidence.id,))

    def test_report_for_different_provenance_is_invalid(self):
        evidence = self.make_evidence()
        other = self.make_evidence(version="v2")
        report = self.qualified_report(other)
        readiness = review_claim_evidence_readiness(
            self.make_claim(evidence.id),
            (evidence,),
            (report,),
            source_ids={evidence.id: "science:registered"},
        )
        self.assertEqual(readiness.status, AssessmentReadinessStatus.BLOCKED)
        self.assertEqual(readiness.invalid_qualification_ids, (other.id,))

    def test_report_for_different_proposition_is_invalid(self):
        evidence = self.make_evidence()
        report = qualify_evidence_candidate(
            evidence,
            "A different proposition.",
            trusted_source_id="science:registered",
            trusted_source_digest=evidence.provenance.source_digest,
            trusted_source_status="current",
            trusted_source_locators=("line:1",),
        )
        readiness = review_claim_evidence_readiness(
            self.make_claim(evidence.id),
            (evidence,),
            (report,),
            source_ids={evidence.id: "science:registered"},
        )
        self.assertEqual(readiness.status, AssessmentReadinessStatus.BLOCKED)
        self.assertEqual(readiness.invalid_qualification_ids, (evidence.id,))

    def test_report_for_different_registered_source_is_invalid(self):
        evidence = self.make_evidence()
        report = self.qualified_report(evidence)
        readiness = review_claim_evidence_readiness(
            self.make_claim(evidence.id),
            (evidence,),
            (report,),
            source_ids={evidence.id: "science:unexpected"},
        )
        self.assertEqual(readiness.status, AssessmentReadinessStatus.BLOCKED)
        self.assertEqual(readiness.invalid_qualification_ids, (evidence.id,))

    def test_explicit_conflicts_keep_claim_in_needs_review(self):
        first = self.make_evidence("e-1")
        second = self.make_evidence("e-2")
        claim = self.make_claim(first.id, second.id)
        reports = (self.qualified_report(first), self.qualified_report(second))
        conflict = EvidenceConflict((first.id, second.id), "Sources disagree.")
        report = review_claim_evidence_readiness(
            claim,
            (first, second),
            reports,
            (conflict,),
            source_ids={
                first.id: "science:registered",
                second.id: "science:registered",
            },
        )
        self.assertEqual(report.status, AssessmentReadinessStatus.NEEDS_REVIEW)
        self.assertEqual(report.explicit_conflicts, (conflict,))

    def test_structural_missing_evidence_blocks_readiness(self):
        evidence = self.make_evidence()
        claim = self.make_claim(evidence.id, "missing")
        report = review_claim_evidence_readiness(
            claim,
            (evidence,),
            (self.qualified_report(evidence),),
            source_ids={evidence.id: "science:registered"},
        )
        self.assertEqual(report.status, AssessmentReadinessStatus.BLOCKED)
        self.assertEqual(report.structural_integrity.value, "incomplete")


if __name__ == "__main__":
    unittest.main()
