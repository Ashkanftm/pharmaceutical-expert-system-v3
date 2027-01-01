"""Structural integrity checks for claim-to-evidence links."""

from dataclasses import dataclass
from enum import StrEnum

from pharma_expert.domain.models import (
    Claim,
    Evidence,
    EvidenceConflict,
    EvidenceRelationshipType,
    EvidenceStatus,
)


class EvidenceIntegrityStatus(StrEnum):
    COMPLETE = "complete"
    INCOMPLETE = "incomplete"


@dataclass(frozen=True, slots=True)
class EvidenceProvenanceGap:
    evidence_id: str
    missing_fields: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class EvidenceIntegrityReport:
    claim_id: str
    status: EvidenceIntegrityStatus
    linked_evidence_count: int
    available_evidence_count: int
    provenance_complete: bool
    supporting_count: int
    contradicting_count: int
    qualifying_count: int
    derived_from_count: int
    contextualizing_count: int
    missing_evidence_ids: tuple[str, ...]
    inactive_evidence_ids: tuple[str, ...]
    invalid_conflicts: tuple[str, ...]
    provenance_gaps: tuple[EvidenceProvenanceGap, ...]
    limitations: tuple[str, ...]


def review_claim_evidence_integrity(
    claim: Claim,
    evidence_records: tuple[Evidence, ...],
    conflicts: tuple[EvidenceConflict, ...] = (),
) -> EvidenceIntegrityReport:
    """Check link integrity and provenance presence, never scientific truth."""
    if not isinstance(claim, Claim):
        raise TypeError("claim must be a Claim")
    if not isinstance(evidence_records, tuple) or any(
        not isinstance(item, Evidence) for item in evidence_records
    ):
        raise TypeError("evidence_records must be a tuple of Evidence")
    if not isinstance(conflicts, tuple) or any(
        not isinstance(item, EvidenceConflict) for item in conflicts
    ):
        raise TypeError("conflicts must be a tuple of EvidenceConflict")
    evidence_ids = tuple(item.id for item in evidence_records)
    if len(evidence_ids) != len(set(evidence_ids)):
        raise ValueError("evidence record IDs must be unique")

    by_id = {item.id: item for item in evidence_records}
    linked_ids = set(claim.evidence_ids)
    missing = tuple(
        evidence_id for evidence_id in claim.evidence_ids if evidence_id not in by_id
    )
    inactive = tuple(
        evidence_id
        for evidence_id in claim.evidence_ids
        if evidence_id in by_id
        and by_id[evidence_id].status
        in {EvidenceStatus.SUPERSEDED, EvidenceStatus.RETRACTED}
    )
    relationship_counts = {
        relationship: sum(
            item.relationship is relationship for item in claim.relationships
        )
        for relationship in EvidenceRelationshipType
    }
    invalid_conflicts = tuple(
        conflict.description
        for conflict in conflicts
        if not set(conflict.evidence_ids).issubset(linked_ids)
        or not set(conflict.evidence_ids).issubset(by_id)
    )
    provenance_gaps = tuple(
        EvidenceProvenanceGap(
            evidence_id,
            tuple(
                field_name
                for field_name, value in (
                    ("source_version", by_id[evidence_id].provenance.source_version),
                    ("source_digest", by_id[evidence_id].provenance.source_digest),
                    ("locator", by_id[evidence_id].provenance.locator),
                )
                if value is None
            ),
        )
        for evidence_id in claim.evidence_ids
        if evidence_id in by_id
        and any(
            value is None
            for value in (
                by_id[evidence_id].provenance.source_version,
                by_id[evidence_id].provenance.source_digest,
                by_id[evidence_id].provenance.locator,
            )
        )
    )
    incomplete = (
        not claim.evidence_ids
        or bool(missing)
        or bool(inactive)
        or bool(invalid_conflicts)
    )
    return EvidenceIntegrityReport(
        claim.id,
        EvidenceIntegrityStatus.INCOMPLETE
        if incomplete
        else EvidenceIntegrityStatus.COMPLETE,
        len(claim.evidence_ids),
        len(claim.evidence_ids) - len(missing),
        not provenance_gaps,
        relationship_counts[EvidenceRelationshipType.SUPPORTS],
        relationship_counts[EvidenceRelationshipType.CONTRADICTS],
        relationship_counts[EvidenceRelationshipType.QUALIFIES],
        relationship_counts[EvidenceRelationshipType.DERIVED_FROM],
        relationship_counts[EvidenceRelationshipType.CONTEXTUALIZES],
        missing,
        inactive,
        invalid_conflicts,
        provenance_gaps,
        (
            "This is a structural link/provenance check, not evidence-quality assessment.",
            "It does not determine scientific truth, causality, clinical relevance or treatment.",
            "Conflict records are checked for valid links; conflict resolution is not performed.",
        ),
    )
