"""Concrete, bounded capability handlers wired into the Professor runtime."""

from collections.abc import Mapping
from typing import cast

from pharma_expert.application.claim_evidence_readiness import (
    review_claim_evidence_readiness,
)
from pharma_expert.application.evidence_integrity import review_claim_evidence_integrity
from pharma_expert.application.evidence_qualification import (
    EvidenceQualificationReport,
    qualify_evidence_candidate,
)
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
        "contextualizing_count": report.contextualizing_count,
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


def review_claim_evidence_readiness_capability(
    payload: Mapping[str, object],
) -> object:
    """Combine source qualification with claim structure without inferring an outcome."""
    claim = payload.get("claim")
    evidence_records = payload.get("evidence_records")
    conflicts = payload.get("conflicts", ())
    qualification_reports = payload.get("qualification_reports")
    source_ids = payload.get("source_ids")
    if source_ids is not None and (
        not isinstance(source_ids, Mapping)
        or any(
            not isinstance(key, str) or not isinstance(value, str) or not value.strip()
            for key, value in source_ids.items()
        )
    ):
        raise TypeError("source_ids must map evidence IDs to nonblank source IDs")
    typed_source_ids = (
        cast(Mapping[str, str], source_ids) if source_ids is not None else None
    )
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
    if qualification_reports is None:
        qualification_reports = tuple(
            qualify_evidence_candidate(item, claim.statement)
            for item in evidence_records
            if item.id in claim.evidence_ids
        )
    if not isinstance(qualification_reports, tuple) or any(
        not isinstance(item, EvidenceQualificationReport)
        for item in qualification_reports
    ):
        raise TypeError(
            "qualification_reports must be a tuple of qualification reports"
        )
    report = review_claim_evidence_readiness(
        claim, evidence_records, qualification_reports, conflicts, typed_source_ids
    )
    return {
        "claim_id": report.claim_id,
        "readiness": report.status.value,
        "structural_integrity": report.structural_integrity.value,
        "evidence": [
            {
                "evidence_id": item.evidence_id,
                "relationship": item.relationship.value,
                "evidence_status": (
                    item.evidence_status.value if item.evidence_status else None
                ),
                "qualification_status": (
                    item.qualification_status.value
                    if item.qualification_status
                    else None
                ),
                "failed_criteria": list(item.failed_criteria),
                "unknown_criteria": list(item.unknown_criteria),
            }
            for item in report.items
        ],
        "missing_qualification_ids": list(report.missing_qualification_ids),
        "invalid_qualification_ids": list(report.invalid_qualification_ids),
        "unqualified_evidence_ids": list(report.unqualified_evidence_ids),
        "needs_review_evidence_ids": list(report.needs_review_evidence_ids),
        "explicit_conflicts": [
            {
                "evidence_ids": list(item.evidence_ids),
                "description": item.description,
            }
            for item in report.explicit_conflicts
        ],
        "limitations": list(report.limitations),
        "assessment_outcome": None,
    }


def qualify_evidence_capability(payload: Mapping[str, object]) -> object:
    """Screen provenance and digest integrity without claiming scientific validity."""
    evidence = payload.get("evidence")
    proposition = payload.get("proposition")
    source_content = payload.get("source_content")
    trusted_source_id = payload.get("trusted_source_id")
    trusted_source_digest = payload.get("trusted_source_digest")
    trusted_source_status = payload.get("trusted_source_status")
    trusted_source_locators = payload.get("trusted_source_locators")
    method_id = payload.get("method_id")
    method_description = payload.get("method_description")
    limitations = payload.get("limitations", ())
    if not isinstance(evidence, Evidence):
        raise TypeError("evidence must be an Evidence record")
    if not isinstance(proposition, str):
        raise TypeError("proposition must be text")
    if source_content is not None and not isinstance(source_content, str):
        raise TypeError("source_content must be text")
    if trusted_source_id is not None and not isinstance(trusted_source_id, str):
        raise TypeError("trusted_source_id must be text")
    if trusted_source_digest is not None and not isinstance(trusted_source_digest, str):
        raise TypeError("trusted_source_digest must be text")
    if trusted_source_status is not None and not isinstance(trusted_source_status, str):
        raise TypeError("trusted_source_status must be text")
    if trusted_source_locators is not None and (
        not isinstance(trusted_source_locators, tuple)
        or any(not isinstance(item, str) for item in trusted_source_locators)
    ):
        raise TypeError("trusted_source_locators must be a tuple of strings")
    if method_id is not None and not isinstance(method_id, str):
        raise TypeError("method_id must be text")
    if method_description is not None and not isinstance(method_description, str):
        raise TypeError("method_description must be text")
    if not isinstance(limitations, tuple):
        raise TypeError("limitations must be a tuple of strings")
    report = qualify_evidence_candidate(
        evidence,
        proposition,
        source_content=source_content,
        trusted_source_id=trusted_source_id,
        trusted_source_digest=trusted_source_digest,
        trusted_source_status=trusted_source_status,
        trusted_source_locators=trusted_source_locators,
        method_id=method_id,
        method_description=method_description,
        limitations=limitations,
    )
    return {
        "evidence_id": report.evidence_id,
        "proposition": report.proposition,
        "status": report.status.value,
        "policy_version": report.policy_version,
        "method_version": report.method_version,
        "provenance": {
            "source_uri": report.source_uri,
            "registered_source_id": report.registered_source_id,
            "source_version": report.source_version,
            "source_digest": report.source_digest,
            "locator": report.locator,
        },
        "method": {
            "method_id": report.method_id,
            "description": report.method_description,
        },
        "uncertainty": report.uncertainty.value,
        "criteria": [
            {
                "criterion_id": item.criterion_id,
                "status": item.status.value,
                "rationale": item.rationale,
                "evidence_refs": list(item.evidence_refs),
            }
            for item in report.criteria
        ],
        "limitations": list(report.limitations),
    }
