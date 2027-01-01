"""Deterministic evidence screening; never equates metadata with scientific validity."""

import hashlib
import re
from dataclasses import dataclass
from enum import StrEnum

from pharma_expert.domain.models import Evidence, EvidenceStatus, UncertaintyLevel

_POLICY_VERSION_V1_0 = "evidence-qualification-policy:1.0.0"
_METHOD_VERSION_V1_0 = "deterministic-evidence-screen:1.0.0"
_POLICY_VERSION = "evidence-qualification-policy:1.1.0"
_METHOD_VERSION = "deterministic-evidence-screen:1.1.0"
_SHA256 = re.compile(r"^(?:sha256:)?([0-9a-fA-F]{64})$")
_REQUIRED_CRITERIA_V1_0 = frozenset(
    {
        "provenance_completeness",
        "content_digest_consistency",
        "source_binding",
        "proposition_relevance",
        "methodology_validity",
        "limitations_documentation",
        "evidence_lifecycle",
    }
)
_REQUIRED_CRITERIA = _REQUIRED_CRITERIA_V1_0 | frozenset(
    {"source_authenticity", "source_authority", "source_currency"}
)
_REQUIRED_CRITERIA_BY_POLICY = {
    _POLICY_VERSION_V1_0: _REQUIRED_CRITERIA_V1_0,
    _POLICY_VERSION: _REQUIRED_CRITERIA,
}


class CriterionStatus(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    UNKNOWN = "unknown"


class QualificationStatus(StrEnum):
    QUALIFIED = "qualified"
    NEEDS_REVIEW = "needs_review"
    UNQUALIFIED = "unqualified"


@dataclass(frozen=True, slots=True)
class QualificationCriterion:
    criterion_id: str
    status: CriterionStatus
    rationale: str
    evidence_refs: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.criterion_id.strip() or not self.rationale.strip():
            raise ValueError("criterion ID and rationale must be nonblank")
        if not isinstance(self.status, CriterionStatus):
            raise ValueError("criterion status is invalid")
        if not self.evidence_refs or any(
            not isinstance(item, str) or not item.strip() for item in self.evidence_refs
        ):
            raise ValueError("criterion evidence references must be nonblank")
        if len(self.evidence_refs) != len(set(self.evidence_refs)):
            raise ValueError("criterion evidence references must be unique")


@dataclass(frozen=True, slots=True)
class EvidenceQualificationReport:
    evidence_id: str
    proposition: str
    status: QualificationStatus
    policy_version: str
    method_version: str
    source_uri: str
    registered_source_id: str | None
    source_version: str | None
    source_digest: str | None
    locator: str | None
    method_id: str | None
    method_description: str | None
    uncertainty: UncertaintyLevel
    criteria: tuple[QualificationCriterion, ...]
    limitations: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.evidence_id.strip() or not self.proposition.strip():
            raise ValueError("evidence ID and proposition must be nonblank")
        if not self.policy_version.strip() or not self.method_version.strip():
            raise ValueError("policy and method versions must be nonblank")
        if (
            self.registered_source_id is not None
            and not self.registered_source_id.strip()
        ):
            raise ValueError("registered source ID must be nonblank when supplied")
        if not isinstance(self.status, QualificationStatus):
            raise ValueError("qualification status is invalid")
        if not isinstance(self.uncertainty, UncertaintyLevel):
            raise ValueError("qualification uncertainty is invalid")
        if not self.criteria:
            raise ValueError("qualification report must contain assessment criteria")
        if len({item.criterion_id for item in self.criteria}) != len(self.criteria):
            raise ValueError("qualification criteria must be unique")
        required_criteria = _REQUIRED_CRITERIA_BY_POLICY.get(self.policy_version)
        if required_criteria is not None:
            present = {item.criterion_id for item in self.criteria}
            missing = required_criteria - present
            if missing:
                raise ValueError(
                    "qualification report is missing required criteria: "
                    + ", ".join(sorted(missing))
                )
            detached = tuple(
                item.criterion_id
                for item in self.criteria
                if item.criterion_id in _REQUIRED_CRITERIA
                and self.evidence_id not in item.evidence_refs
            )
            if detached:
                raise ValueError(
                    "required criteria must reference the report evidence: "
                    + ", ".join(sorted(detached))
                )
        statuses = tuple(item.status for item in self.criteria)
        if self.status is QualificationStatus.QUALIFIED and any(
            item is not CriterionStatus.PASS for item in statuses
        ):
            raise ValueError("qualified evidence requires every criterion to pass")
        if self.status is QualificationStatus.UNQUALIFIED and (
            CriterionStatus.FAIL not in statuses
        ):
            raise ValueError(
                "unqualified evidence requires at least one failed criterion"
            )
        if self.status is QualificationStatus.NEEDS_REVIEW and (
            CriterionStatus.UNKNOWN not in statuses or CriterionStatus.FAIL in statuses
        ):
            raise ValueError("needs-review evidence requires unknowns and no failures")


def _expected_digest(value: str) -> str | None:
    match = _SHA256.fullmatch(value.strip())
    return match.group(1).lower() if match else None


def qualify_evidence_candidate(
    evidence: Evidence,
    proposition: str,
    *,
    source_content: str | None = None,
    trusted_source_id: str | None = None,
    trusted_source_digest: str | None = None,
    trusted_source_status: str | None = None,
    trusted_source_locators: tuple[str, ...] | None = None,
    method_id: str | None = None,
    method_description: str | None = None,
    limitations: tuple[str, ...] = (),
) -> EvidenceQualificationReport:
    """Check provenance, registry binding and declared-digest consistency.

    When trusted registry metadata is supplied, the exact source version and
    digest are checked against it. Without that binding, supplied UTF-8 text is
    compared only with the digest declared on the evidence record. Neither path
    establishes proposition relevance, methodological validity, source
    authority, or scientific truth.
    """
    if not isinstance(evidence, Evidence):
        raise TypeError("evidence must be an Evidence record")
    if not isinstance(proposition, str) or not proposition.strip():
        raise ValueError("proposition must be nonblank text")
    if source_content is not None and not isinstance(source_content, str):
        raise TypeError("source_content must be text when supplied")
    if trusted_source_digest is not None and not isinstance(trusted_source_digest, str):
        raise TypeError("trusted_source_digest must be text when supplied")
    if trusted_source_id is not None and (
        not isinstance(trusted_source_id, str) or not trusted_source_id.strip()
    ):
        raise ValueError("trusted_source_id must be nonblank text when supplied")
    if trusted_source_status is not None and not isinstance(trusted_source_status, str):
        raise TypeError("trusted_source_status must be text when supplied")
    if trusted_source_locators is not None and (
        not isinstance(trusted_source_locators, tuple)
        or any(
            not isinstance(item, str) or not item.strip()
            for item in trusted_source_locators
        )
    ):
        raise TypeError("trusted_source_locators must be a tuple of nonblank strings")
    if method_id is not None and (
        not isinstance(method_id, str) or not method_id.strip()
    ):
        raise ValueError("method_id must be nonblank text when supplied")
    if method_description is not None and (
        not isinstance(method_description, str) or not method_description.strip()
    ):
        raise ValueError("method_description must be nonblank text when supplied")
    if not isinstance(limitations, tuple) or any(
        not isinstance(item, str) or not item.strip() for item in limitations
    ):
        raise TypeError("limitations must be a tuple of nonblank strings")
    if len(limitations) != len(set(limitations)):
        raise ValueError("limitations must be unique")

    provenance = evidence.provenance
    missing = tuple(
        name
        for name, value in (
            ("source_version", provenance.source_version),
            ("source_digest", provenance.source_digest),
            ("locator", provenance.locator),
        )
        if value is None or not value.strip()
    )
    criteria: list[QualificationCriterion] = [
        QualificationCriterion(
            "provenance_completeness",
            CriterionStatus.FAIL if missing else CriterionStatus.PASS,
            (
                "Required source version, digest and locator are present."
                if not missing
                else "Missing required provenance fields: " + ", ".join(missing)
            ),
            (evidence.id,),
        )
    ]

    expected = (
        _expected_digest(provenance.source_digest)
        if provenance.source_digest is not None
        else None
    )
    trusted_digest = (
        _expected_digest(trusted_source_digest)
        if trusted_source_digest is not None
        else None
    )
    if provenance.source_digest is not None and expected is None:
        integrity_status = CriterionStatus.FAIL
        integrity_rationale = "Source digest is not a valid SHA-256 value."
    elif trusted_source_status is not None:
        if trusted_source_id is None:
            integrity_status = CriterionStatus.FAIL
            integrity_rationale = (
                "The trusted source registry identity was not preserved."
            )
        elif trusted_source_status != "current":
            integrity_status = CriterionStatus.FAIL
            integrity_rationale = (
                "The exact source version is not active in the local source registry."
            )
        elif trusted_digest is None:
            integrity_status = CriterionStatus.FAIL
            integrity_rationale = (
                "The trusted source registry did not provide a valid SHA-256 digest."
            )
        else:
            integrity_status = (
                CriterionStatus.PASS
                if trusted_digest == expected
                else CriterionStatus.FAIL
            )
            integrity_rationale = (
                "Trusted registry digest matches the evidence digest."
                if trusted_digest == expected
                else "Trusted registry digest does not match the evidence digest."
            )
    elif source_content is None:
        integrity_status = CriterionStatus.UNKNOWN
        integrity_rationale = "Source text was not supplied; declared-digest consistency cannot be checked."
    else:
        try:
            actual = hashlib.sha256(
                source_content.encode("utf-8", errors="strict")
            ).hexdigest()
        except UnicodeEncodeError:
            integrity_status = CriterionStatus.FAIL
            integrity_rationale = "Source content cannot be encoded as valid UTF-8."
        else:
            integrity_status = (
                CriterionStatus.PASS if actual == expected else CriterionStatus.FAIL
            )
            integrity_rationale = (
                "Computed SHA-256 matches the digest declared on this evidence record; this is consistency, not independent source authentication."
                if actual == expected
                else "Computed SHA-256 does not match the digest declared on this evidence record."
            )
    criteria.append(
        QualificationCriterion(
            "content_digest_consistency",
            integrity_status,
            integrity_rationale,
            (evidence.id,),
        )
    )

    if trusted_source_status is None:
        source_binding_status = CriterionStatus.UNKNOWN
        source_binding_rationale = "The evidence digest is not resolved against an immutable registered source artifact."
    elif trusted_source_id is None:
        source_binding_status = CriterionStatus.FAIL
        source_binding_rationale = (
            "The trusted source registry identity was not preserved."
        )
    elif trusted_source_status != "current":
        source_binding_status = CriterionStatus.FAIL
        source_binding_rationale = "The exact source version is missing or not active in the local source registry."
    elif trusted_digest is None or trusted_digest != expected:
        source_binding_status = CriterionStatus.FAIL
        source_binding_rationale = "The trusted source registry digest is invalid or differs from the evidence digest."
    elif (
        trusted_source_locators is None
        or provenance.locator not in trusted_source_locators
    ):
        source_binding_status = CriterionStatus.FAIL
        source_binding_rationale = "The evidence locator does not resolve to a chunk in the exact registered source version."
    else:
        source_binding_status = CriterionStatus.PASS
        source_binding_rationale = "The registered source ID, exact version, digest and locator match the active immutable local registration."
    criteria.append(
        QualificationCriterion(
            "source_binding",
            source_binding_status,
            source_binding_rationale,
            (evidence.id,),
        )
    )
    criteria.extend(
        (
            QualificationCriterion(
                "source_authenticity",
                CriterionStatus.UNKNOWN,
                "The local registry proves captured-byte identity, not the external origin or authenticity of the publisher.",
                (evidence.id,),
            ),
            QualificationCriterion(
                "source_authority",
                CriterionStatus.UNKNOWN,
                "No authenticated issuer identity or approved source-authority evidence is available; local registration alone cannot establish authority.",
                (evidence.id,),
            ),
            QualificationCriterion(
                "source_currency",
                CriterionStatus.UNKNOWN,
                "No domain-specific freshness rule or verified publication/update date is available; local registry status only identifies the active registered version.",
                (evidence.id,),
            ),
        )
    )
    criteria.append(
        QualificationCriterion(
            "proposition_relevance",
            CriterionStatus.UNKNOWN,
            "No validated semantic relevance evaluator is available; lexical overlap is not qualification.",
            (evidence.id,),
        )
    )
    method_documented = bool(method_id and method_description)
    criteria.append(
        QualificationCriterion(
            "methodology_validity",
            CriterionStatus.UNKNOWN,
            (
                "Method metadata is recorded, but scientific adequacy and reproducibility have not been evaluated."
                if method_documented
                else "Method metadata is incomplete and methodological validity has not been evaluated."
            ),
            (evidence.id,),
        )
    )
    criteria.append(
        QualificationCriterion(
            "limitations_documentation",
            CriterionStatus.PASS if limitations else CriterionStatus.UNKNOWN,
            (
                "At least one limitation is explicitly recorded; completeness and adequacy are not independently established."
                if limitations
                else "No limitations were supplied; their existence and adequacy are unknown."
            ),
            (evidence.id,),
        )
    )

    if evidence.status in {EvidenceStatus.SUPERSEDED, EvidenceStatus.RETRACTED}:
        criteria.append(
            QualificationCriterion(
                "evidence_lifecycle",
                CriterionStatus.FAIL,
                "Superseded or retracted evidence cannot be qualified as current.",
                (evidence.id,),
            )
        )
    else:
        criteria.append(
            QualificationCriterion(
                "evidence_lifecycle",
                CriterionStatus.PASS,
                "Evidence is not marked superseded or retracted.",
                (evidence.id,),
            )
        )

    statuses = tuple(item.status for item in criteria)
    if CriterionStatus.FAIL in statuses:
        overall = QualificationStatus.UNQUALIFIED
    elif all(status is CriterionStatus.PASS for status in statuses):
        overall = QualificationStatus.QUALIFIED
    else:
        overall = QualificationStatus.NEEDS_REVIEW

    return EvidenceQualificationReport(
        evidence.id,
        proposition.strip(),
        overall,
        _POLICY_VERSION,
        _METHOD_VERSION,
        provenance.source_uri,
        trusted_source_id,
        provenance.source_version,
        provenance.source_digest,
        provenance.locator,
        method_id,
        method_description,
        UncertaintyLevel.NOT_ESTIMATED,
        tuple(criteria),
        (
            "This screening does not authenticate a source artifact or determine scientific truth, causality, clinical relevance or treatment.",
            "Registry binding proves local artifact/version/locator identity only; source authenticity, source authority, source currency, proposition relevance and methodological validity remain UNKNOWN without distinct validated evidence and evaluators.",
            "A NEEDS_REVIEW result is not a positive evidence qualification and must not be used as clinical authorization.",
        ),
    )
