import hashlib
import unittest
from dataclasses import replace
from datetime import UTC, datetime

from pharma_expert.application.evidence_qualification import (
    CriterionStatus,
    QualificationStatus,
    qualify_evidence_candidate,
)
from pharma_expert.domain.models import (
    Evidence,
    EvidenceKind,
    EvidenceStatus,
    Provenance,
)


class EvidenceQualificationTests(unittest.TestCase):
    def make_evidence(
        self,
        content: str,
        *,
        source_version: str | None = "v1",
        locator: str | None = "page:1",
        status: EvidenceStatus = EvidenceStatus.CURRENT,
        digest: str | None = None,
    ) -> Evidence:
        source_digest = digest or hashlib.sha256(content.encode("utf-8")).hexdigest()
        return Evidence(
            "evidence-1",
            EvidenceKind.DOCUMENT,
            "A controlled synthetic evidence summary.",
            Provenance(
                "Synthetic source",
                "urn:test:source-1",
                datetime(2026, 12, 30, tzinfo=UTC),
                locator,
                source_version,
                source_digest,
            ),
            status=status,
        )

    def test_matching_digest_is_screened_but_semantic_quality_stays_unknown(self):
        content = "A synthetic source statement."
        report = qualify_evidence_candidate(
            self.make_evidence(content),
            "The proposition to be assessed.",
            source_content=content,
            method_id="method-1",
            method_description="Declared synthetic method.",
            limitations=("Synthetic fixture only.",),
        )
        self.assertEqual(report.status, QualificationStatus.NEEDS_REVIEW)
        criteria = {item.criterion_id: item for item in report.criteria}
        self.assertEqual(
            criteria["provenance_completeness"].status, CriterionStatus.PASS
        )
        self.assertEqual(
            criteria["content_digest_consistency"].status, CriterionStatus.PASS
        )
        self.assertEqual(
            criteria["proposition_relevance"].status, CriterionStatus.UNKNOWN
        )
        self.assertEqual(
            criteria["methodology_validity"].status, CriterionStatus.UNKNOWN
        )
        self.assertEqual(
            criteria["limitations_documentation"].status, CriterionStatus.PASS
        )

    def test_digest_mismatch_makes_candidate_unqualified(self):
        evidence = self.make_evidence(
            "original source bytes",
            digest=hashlib.sha256(b"different source bytes").hexdigest(),
        )
        report = qualify_evidence_candidate(
            evidence,
            "A proposition.",
            source_content="original source bytes",
        )
        self.assertEqual(report.status, QualificationStatus.UNQUALIFIED)
        criterion = next(
            item
            for item in report.criteria
            if item.criterion_id == "content_digest_consistency"
        )
        self.assertEqual(criterion.status, CriterionStatus.FAIL)

    def test_missing_source_bytes_remain_unknown_not_pass(self):
        report = qualify_evidence_candidate(
            self.make_evidence("source"),
            "A proposition.",
        )
        criterion = next(
            item
            for item in report.criteria
            if item.criterion_id == "content_digest_consistency"
        )
        self.assertEqual(criterion.status, CriterionStatus.UNKNOWN)
        self.assertEqual(report.status, QualificationStatus.NEEDS_REVIEW)

    def test_missing_required_provenance_fails(self):
        report = qualify_evidence_candidate(
            self.make_evidence("source", source_version=None, locator=None),
            "A proposition.",
        )
        criterion = next(
            item
            for item in report.criteria
            if item.criterion_id == "provenance_completeness"
        )
        self.assertEqual(criterion.status, CriterionStatus.FAIL)
        self.assertEqual(report.status, QualificationStatus.UNQUALIFIED)

    def test_retracted_evidence_cannot_be_qualified(self):
        report = qualify_evidence_candidate(
            self.make_evidence("source", status=EvidenceStatus.RETRACTED),
            "A proposition.",
            source_content="source",
        )
        criterion = next(
            item
            for item in report.criteria
            if item.criterion_id == "evidence_lifecycle"
        )
        self.assertEqual(criterion.status, CriterionStatus.FAIL)
        self.assertEqual(report.status, QualificationStatus.UNQUALIFIED)

    def test_unregistered_source_version_fails_source_binding(self):
        evidence = self.make_evidence("source")
        report = qualify_evidence_candidate(
            evidence,
            "A proposition.",
            trusted_source_id="resource:registered",
            trusted_source_digest=evidence.provenance.source_digest,
            trusted_source_status="not_found",
        )
        criterion = next(
            item for item in report.criteria if item.criterion_id == "source_binding"
        )
        self.assertEqual(criterion.status, CriterionStatus.FAIL)
        self.assertEqual(report.status, QualificationStatus.UNQUALIFIED)

    def test_registered_source_must_contain_the_exact_evidence_locator(self):
        evidence = self.make_evidence("source")
        report = qualify_evidence_candidate(
            evidence,
            "A proposition.",
            trusted_source_id="resource:registered",
            trusted_source_digest=evidence.provenance.source_digest,
            trusted_source_status="current",
            trusted_source_locators=("line:2",),
        )
        criterion = next(
            item for item in report.criteria if item.criterion_id == "source_binding"
        )
        self.assertEqual(criterion.status, CriterionStatus.FAIL)
        self.assertEqual(report.status, QualificationStatus.UNQUALIFIED)

    def test_registered_source_identity_is_required_for_source_binding(self):
        evidence = self.make_evidence("source")
        report = qualify_evidence_candidate(
            evidence,
            "A proposition.",
            trusted_source_digest=evidence.provenance.source_digest,
            trusted_source_status="current",
            trusted_source_locators=("page:1",),
        )
        criterion = next(
            item for item in report.criteria if item.criterion_id == "source_binding"
        )
        self.assertEqual(criterion.status, CriterionStatus.FAIL)
        self.assertIsNone(report.registered_source_id)
        self.assertEqual(report.status, QualificationStatus.UNQUALIFIED)

    def test_exact_registered_source_identity_is_preserved(self):
        evidence = self.make_evidence("source")
        report = qualify_evidence_candidate(
            evidence,
            "A proposition.",
            trusted_source_id="resource:registered",
            trusted_source_digest=evidence.provenance.source_digest,
            trusted_source_status="current",
            trusted_source_locators=("page:1",),
        )
        criterion = next(
            item for item in report.criteria if item.criterion_id == "source_binding"
        )
        self.assertEqual(criterion.status, CriterionStatus.PASS)
        self.assertEqual(report.registered_source_id, "resource:registered")

    def test_registry_binding_does_not_imply_authenticity_authority_or_currency(self):
        evidence = self.make_evidence("source")
        report = qualify_evidence_candidate(
            evidence,
            "A proposition.",
            trusted_source_id="resource:registered",
            trusted_source_digest=evidence.provenance.source_digest,
            trusted_source_status="current",
            trusted_source_locators=("page:1",),
        )
        criteria = {item.criterion_id: item for item in report.criteria}
        self.assertEqual(report.policy_version, "evidence-qualification-policy:1.1.0")
        self.assertEqual(report.method_version, "deterministic-evidence-screen:1.1.0")
        self.assertEqual(criteria["source_binding"].status, CriterionStatus.PASS)
        for criterion_id in (
            "source_authenticity",
            "source_authority",
            "source_currency",
        ):
            with self.subTest(criterion_id=criterion_id):
                self.assertEqual(
                    criteria[criterion_id].status, CriterionStatus.UNKNOWN
                )
        self.assertEqual(report.status, QualificationStatus.NEEDS_REVIEW)

    def test_legacy_policy_reports_keep_their_original_required_criteria(self):
        report = qualify_evidence_candidate(
            self.make_evidence("source"), "A proposition."
        )
        legacy_criteria = tuple(
            item
            for item in report.criteria
            if item.criterion_id not in {
                "source_authenticity",
                "source_authority",
                "source_currency",
            }
        )
        legacy = replace(
            report,
            policy_version="evidence-qualification-policy:1.0.0",
            method_version="deterministic-evidence-screen:1.0.0",
            criteria=legacy_criteria,
        )
        self.assertEqual(len(legacy.criteria), 7)
        self.assertEqual(legacy.status, QualificationStatus.NEEDS_REVIEW)
    def test_invalid_digest_is_rejected_as_integrity_failure(self):
        report = qualify_evidence_candidate(
            self.make_evidence("source", digest="not-a-sha256"),
            "A proposition.",
            source_content="source",
        )
        criterion = next(
            item
            for item in report.criteria
            if item.criterion_id == "content_digest_consistency"
        )
        self.assertEqual(criterion.status, CriterionStatus.FAIL)
        self.assertEqual(report.status, QualificationStatus.UNQUALIFIED)

    def test_rejects_duplicate_or_blank_limitations(self):
        evidence = self.make_evidence("source")
        with self.assertRaises(ValueError):
            qualify_evidence_candidate(
                evidence, "A proposition.", limitations=("same", "same")
            )
        with self.assertRaises(TypeError):
            qualify_evidence_candidate(
                evidence, "A proposition.", limitations=["not-a-tuple"]
            )

    def test_qualification_report_requires_complete_policy_criteria(self):
        report = qualify_evidence_candidate(
            self.make_evidence("source"),
            "A proposition.",
        )
        with self.assertRaises(ValueError):
            replace(report, criteria=())
        with self.assertRaises(ValueError):
            replace(
                report,
                criteria=tuple(
                    item
                    for item in report.criteria
                    if item.criterion_id != "methodology_validity"
                ),
            )

    def test_qualification_criteria_must_reference_the_report_evidence(self):
        report = qualify_evidence_candidate(
            self.make_evidence("source"),
            "A proposition.",
        )
        detached = tuple(
            replace(item, evidence_refs=("different-evidence",))
            if item.criterion_id == "source_binding"
            else item
            for item in report.criteria
        )
        with self.assertRaisesRegex(ValueError, "must reference the report evidence"):
            replace(report, criteria=detached)


if __name__ == "__main__":
    unittest.main()
