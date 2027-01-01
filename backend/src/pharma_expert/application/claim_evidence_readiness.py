"""Conservative claim-evidence readiness review; never infers scientific truth."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum

from pharma_expert.application.evidence_integrity import (
    EvidenceIntegrityStatus,
    review_claim_evidence_integrity,
)
from pharma_expert.application.evidence_qualification import (
    CriterionStatus,
    EvidenceQualificationReport,
    QualificationStatus,
)
from pharma_expert.domain.models import (
    Claim,
    Evidence,
    EvidenceConflict,
    EvidenceRelationshipType,
    EvidenceStatus,
)


class AssessmentReadinessStatus(StrEnum):
    BLOCKED = "blocked"
    NEEDS_REVIEW = "needs_review"
    READY_FOR_MANUAL_ASSESSMENT = "ready_for_manual_assessment"


@dataclass(frozen=True, slots=True)
class ClaimEvidenceReadinessItem:
    evidence_id: str
    relationship: EvidenceRelationshipType
    evidence_status: EvidenceStatus | None
    qualification_status: QualificationStatus | None
    failed_criteria: tuple[str, ...]
    unknown_criteria: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ClaimEvidenceReadinessReport:
    claim_id: str
    status: AssessmentReadinessStatus
    structural_integrity: EvidenceIntegrityStatus
    items: tuple[ClaimEvidenceReadinessItem, ...]
    missing_qualification_ids: tuple[str, ...]
    invalid_qualification_ids: tuple[str, ...]
    unqualified_evidence_ids: tuple[str, ...]
    needs_review_evidence_ids: tuple[str, ...]
    explicit_conflicts: tuple[EvidenceConflict, ...]
    limitations: tuple[str, ...]


def review_claim_evidence_readiness(
    claim: Claim,
    evidence_records: tuple[Evidence, ...],
    qualification_reports: tuple[EvidenceQualificationReport, ...],
    conflicts: tuple[EvidenceConflict, ...] = (),
    source_ids: Mapping[str, str] | None = None,
) -> ClaimEvidenceReadinessReport:
    """Combine structural integrity with A-07 reports without deciding a claim."""
    if not isinstance(qualification_reports, tuple) or any(
        not isinstance(item, EvidenceQualificationReport)
        for item in qualification_reports
    ):
        raise TypeError(
            "qualification_reports must be a tuple of qualification reports"
        )
    report_ids = tuple(item.evidence_id for item in qualification_reports)
    if len(report_ids) != len(set(report_ids)):
        raise ValueError("qualification report evidence IDs must be unique")
    if source_ids is not None and (
        not isinstance(source_ids, Mapping)
        or any(
            not isinstance(key, str)
            or not isinstance(value, str)
            or not value.strip()
            for key, value in source_ids.items()
        )
    ):
        raise TypeError("source_ids must map evidence IDs to nonblank source IDs")

    integrity = review_claim_evidence_integrity(claim, evidence_records, conflicts)
    evidence_by_id = {item.id: item for item in evidence_records}
    if source_ids is not None and not set(source_ids).issubset(evidence_by_id):
        raise ValueError("source_ids contains an unknown evidence ID")
    qualification_by_id = {item.evidence_id: item for item in qualification_reports}
    linked_ids = set(claim.evidence_ids)
    invalid_reports = tuple(
        report.evidence_id
        for report in qualification_reports
        if report.evidence_id not in linked_ids
        or report.proposition.strip() != claim.statement.strip()
        or report.registered_source_id
        != (source_ids.get(report.evidence_id) if source_ids is not None else None)
        or (
            (evidence := evidence_by_id.get(report.evidence_id)) is not None
            and (
                report.source_uri != evidence.provenance.source_uri
                or report.source_version != evidence.provenance.source_version
                or report.source_digest != evidence.provenance.source_digest
                or report.locator != evidence.provenance.locator
            )
        )
    )
    missing_reports = tuple(
        evidence_id
        for evidence_id in claim.evidence_ids
        if evidence_id not in qualification_by_id
    )
    unqualified = tuple(
        evidence_id
        for evidence_id in claim.evidence_ids
        if (report := qualification_by_id.get(evidence_id)) is not None
        and report.status is QualificationStatus.UNQUALIFIED
    )
    needs_review = tuple(
        evidence_id
        for evidence_id in claim.evidence_ids
        if (report := qualification_by_id.get(evidence_id)) is not None
        and report.status is QualificationStatus.NEEDS_REVIEW
    )

    relationships = {
        item.evidence_id: item.relationship for item in claim.relationships
    }
    items = tuple(
        ClaimEvidenceReadinessItem(
            evidence_id,
            relationships[evidence_id],
            (
                evidence_by_id[evidence_id].status
                if evidence_id in evidence_by_id
                else None
            ),
            (
                qualification_by_id[evidence_id].status
                if evidence_id in qualification_by_id
                else None
            ),
            (
                tuple(
                    item.criterion_id
                    for item in qualification_by_id[evidence_id].criteria
                    if item.status is CriterionStatus.FAIL
                )
                if evidence_id in qualification_by_id
                else ()
            ),
            (
                tuple(
                    item.criterion_id
                    for item in qualification_by_id[evidence_id].criteria
                    if item.status is CriterionStatus.UNKNOWN
                )
                if evidence_id in qualification_by_id
                else ()
            ),
        )
        for evidence_id in claim.evidence_ids
    )

    if (
        integrity.status is EvidenceIntegrityStatus.INCOMPLETE
        or invalid_reports
        or unqualified
    ):
        status = AssessmentReadinessStatus.BLOCKED
    elif (
        missing_reports
        or needs_review
        or conflicts
        or not integrity.provenance_complete
    ):
        status = AssessmentReadinessStatus.NEEDS_REVIEW
    else:
        status = AssessmentReadinessStatus.READY_FOR_MANUAL_ASSESSMENT

    return ClaimEvidenceReadinessReport(
        claim.id,
        status,
        integrity.status,
        items,
        missing_reports,
        invalid_reports,
        unqualified,
        needs_review,
        conflicts,
        (
            "Readiness is not a scientific assessment outcome and does not determine whether the claim is true.",
            "A READY_FOR_MANUAL_ASSESSMENT result only means structural and configured qualification checks passed; it does not replace professional or scientific judgment.",
            "Proposition relevance and methodological validity remain UNKNOWN until validated evaluators are available.",
        ),
    )
