"""Concrete, bounded capability handlers wired into the Professor runtime."""

from collections.abc import Mapping

from pharma_expert.application.evidence_integrity import review_claim_evidence_integrity
from pharma_expert.application.scientific_review import review_scientific_record
from pharma_expert.domain import Claim, Evidence, EvidenceConflict, ScientificRecord


def review_record_capability(payload: Mapping[str, object]) -> object:
    """Review structural completeness only; never infer scientific validity."""
    record = payload.get("record")
    required = payload.get("required_inputs")
    if not isinstance(record, ScientificRecord):
        raise TypeError("record must be a decoded ScientificRecord")
    if not isinstance(required, (tuple, list)) or any(
        not isinstance(item, str) for item in required
    ):
        raise TypeError("required_inputs must be a sequence of strings")
    return review_scientific_record(record, list(required))


def review_claim_evidence_integrity_capability(
    payload: Mapping[str, object],
) -> object:
    """Check claim/evidence linkage without rating evidence or resolving conflicts."""
    claim = payload.get("claim")
    evidence_records = payload.get("evidence_records")
    conflicts = payload.get("conflicts", ())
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
    report = review_claim_evidence_integrity(claim, evidence_records, conflicts)
    return {
        "claim_id": report.claim_id,
        "status": report.status.value,
        "linked_evidence_count": report.linked_evidence_count,
        "available_evidence_count": report.available_evidence_count,
        "provenance_complete": report.provenance_complete,
        "supporting_count": report.supporting_count,
        "contradicting_count": report.contradicting_count,
        "qualifying_count": report.qualifying_count,
        "derived_from_count": report.derived_from_count,
        "missing_evidence_ids": list(report.missing_evidence_ids),
        "inactive_evidence_ids": list(report.inactive_evidence_ids),
        "invalid_conflicts": list(report.invalid_conflicts),
        "provenance_gaps": [
            {
                "evidence_id": gap.evidence_id,
                "missing_fields": list(gap.missing_fields),
            }
            for gap in report.provenance_gaps
        ],
        "limitations": list(report.limitations),
    }
