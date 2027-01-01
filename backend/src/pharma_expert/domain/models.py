"""Validated domain records for evidence-linked assessments."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from urllib.parse import urlparse


def utc_now() -> datetime:
    return datetime.now(UTC)


def _require_text(value: str, field_name: str) -> None:
    if not value or not value.strip():
        raise ValueError(f"{field_name} must not be blank")


def _require_aware(value: datetime, field_name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must include a timezone")


def _require_unique(values: tuple[str, ...], field_name: str) -> None:
    if len(values) != len(set(values)):
        raise ValueError(f"{field_name} must not contain duplicates")


class EvidenceKind(str, Enum):
    DOCUMENT = "document"
    DATASET = "dataset"
    OBSERVATION = "observation"


class EvidenceRelationshipType(str, Enum):
    # Provisional vocabulary; Catalog examples are not an approved glossary.
    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"
    QUALIFIES = "qualifies"
    DERIVED_FROM = "derived_from"
    CONTEXTUALIZES = "contextualizes"


class EvidenceStatus(str, Enum):
    CURRENT = "current"
    SUPERSEDED = "superseded"
    RETRACTED = "retracted"
    CORRECTED = "corrected"


class ClaimStatus(str, Enum):
    DRAFT = "draft"
    UNDER_REVIEW = "under_review"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class AssessmentStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    INCONCLUSIVE = "inconclusive"


class AssessmentOutcome(str, Enum):
    SUPPORTED = "supported"
    NOT_SUPPORTED = "not_supported"
    MIXED = "mixed"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class UncertaintyLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    NOT_ESTIMATED = "not_estimated"


class TaskStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(frozen=True, slots=True)
class Provenance:
    source_title: str
    source_uri: str
    retrieved_at: datetime
    locator: str | None = None
    source_version: str | None = None
    source_digest: str | None = None
    processing_context: str | None = None

    def __post_init__(self) -> None:
        _require_text(self.source_title, "source_title")
        _require_text(self.source_uri, "source_uri")
        if self.source_uri != self.source_uri.strip():
            raise ValueError("source_uri must not contain surrounding whitespace")
        _require_aware(self.retrieved_at, "retrieved_at")
        parsed = urlparse(self.source_uri)
        if parsed.scheme not in {"https", "http", "urn"}:
            raise ValueError("source_uri must use http, https, or urn")
        if parsed.scheme in {"https", "http"} and not parsed.netloc:
            raise ValueError("http source_uri must include a host")
        if parsed.scheme == "urn" and not parsed.path:
            raise ValueError("urn source_uri must include a namespace-specific string")
        if self.locator is not None:
            _require_text(self.locator, "locator")
        for name in ("source_version", "source_digest", "processing_context"):
            value = getattr(self, name)
            if value is not None:
                _require_text(value, name)


@dataclass(frozen=True, slots=True)
class Evidence:
    id: str
    kind: EvidenceKind
    summary: str
    provenance: Provenance
    recorded_at: datetime = field(default_factory=utc_now)
    status: EvidenceStatus = EvidenceStatus.CURRENT
    supersedes_evidence_id: str | None = None

    def __post_init__(self) -> None:
        _require_text(self.id, "evidence id")
        _require_text(self.summary, "evidence summary")
        if not isinstance(self.kind, EvidenceKind):
            raise ValueError("kind must be an EvidenceKind value")
        if not isinstance(self.status, EvidenceStatus):
            raise ValueError("status must be an EvidenceStatus value")
        _require_aware(self.recorded_at, "recorded_at")
        if self.supersedes_evidence_id is not None:
            _require_text(self.supersedes_evidence_id, "supersedes_evidence_id")
            if self.supersedes_evidence_id == self.id:
                raise ValueError("evidence cannot supersede itself")
            if self.status is not EvidenceStatus.CORRECTED:
                raise ValueError(
                    "evidence with a supersedes link must have corrected status"
                )
        elif self.status is EvidenceStatus.CORRECTED:
            raise ValueError("corrected evidence must identify the record it replaces")


@dataclass(frozen=True, slots=True)
class EvidenceClaimRelationship:
    evidence_id: str
    claim_id: str
    relationship: EvidenceRelationshipType
    source_locator: str | None = None

    def __post_init__(self) -> None:
        _require_text(self.evidence_id, "evidence id")
        _require_text(self.claim_id, "claim id")
        if not isinstance(self.relationship, EvidenceRelationshipType):
            raise ValueError("relationship must be an EvidenceRelationshipType value")
        if self.source_locator is not None:
            _require_text(self.source_locator, "relationship source locator")


@dataclass(frozen=True, slots=True)
class Claim:
    id: str
    statement: str
    evidence_ids: tuple[str, ...] = ()
    relationships: tuple[EvidenceClaimRelationship, ...] = ()
    status: ClaimStatus = ClaimStatus.DRAFT

    def __post_init__(self) -> None:
        _require_text(self.id, "claim id")
        _require_text(self.statement, "claim statement")
        if not isinstance(self.status, ClaimStatus):
            raise ValueError("status must be a ClaimStatus value")
        _require_unique(self.evidence_ids, "evidence_ids")
        for evidence_id in self.evidence_ids:
            _require_text(evidence_id, "evidence id")
        relationship_ids = tuple(item.evidence_id for item in self.relationships)
        _require_unique(relationship_ids, "relationship evidence ids")
        if any(item.claim_id != self.id for item in self.relationships):
            raise ValueError("relationship claim id must match claim id")
        if set(relationship_ids) != set(self.evidence_ids):
            raise ValueError(
                "each linked evidence must have exactly one typed relationship"
            )


@dataclass(frozen=True, slots=True)
class EvidenceConflict:
    evidence_ids: tuple[str, str]
    description: str

    def __post_init__(self) -> None:
        if len(set(self.evidence_ids)) != 2:
            raise ValueError("a conflict must reference two different evidence records")
        for evidence_id in self.evidence_ids:
            _require_text(evidence_id, "conflict evidence id")
        _require_text(self.description, "conflict description")


@dataclass(frozen=True, slots=True)
class Assessment:
    id: str
    claim_id: str
    status: AssessmentStatus = AssessmentStatus.PENDING
    outcome: AssessmentOutcome | None = None
    uncertainty: UncertaintyLevel | None = None
    rationale: str | None = None
    assessed_evidence_ids: tuple[str, ...] = ()
    conflicts: tuple[EvidenceConflict, ...] = ()
    updated_at: datetime = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        _require_text(self.id, "assessment id")
        _require_text(self.claim_id, "claim id")
        if not isinstance(self.status, AssessmentStatus):
            raise ValueError("status must be an AssessmentStatus value")
        if self.outcome is not None and not isinstance(self.outcome, AssessmentOutcome):
            raise ValueError("outcome must be an AssessmentOutcome value")
        if self.uncertainty is not None and not isinstance(
            self.uncertainty, UncertaintyLevel
        ):
            raise ValueError("uncertainty must be an UncertaintyLevel value")
        _require_aware(self.updated_at, "updated_at")
        _require_unique(self.assessed_evidence_ids, "assessed_evidence_ids")
        for evidence_id in self.assessed_evidence_ids:
            _require_text(evidence_id, "assessed evidence id")
        if self.status in {AssessmentStatus.COMPLETED, AssessmentStatus.INCONCLUSIVE}:
            if (
                self.outcome is None
                or self.uncertainty is None
                or self.rationale is None
            ):
                raise ValueError(
                    "a final assessment requires outcome, uncertainty, and rationale"
                )
            _require_text(self.rationale, "assessment rationale")
        elif any(
            (
                self.outcome,
                self.uncertainty,
                self.rationale,
                self.assessed_evidence_ids,
                self.conflicts,
            )
        ):
            raise ValueError(
                "assessment findings may only be set on a final assessment"
            )
        referenced = set(self.assessed_evidence_ids)
        if not isinstance(self.conflicts, tuple) or any(
            not isinstance(conflict, EvidenceConflict) for conflict in self.conflicts
        ):
            raise ValueError("conflicts must contain EvidenceConflict records")
        for conflict in self.conflicts:
            if not set(conflict.evidence_ids).issubset(referenced):
                raise ValueError("conflicts must reference assessed evidence")


@dataclass(frozen=True, slots=True)
class TaskState:
    id: str
    status: TaskStatus = TaskStatus.QUEUED
    detail: str | None = None
    updated_at: datetime = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        _require_text(self.id, "task id")
        if not isinstance(self.status, TaskStatus):
            raise ValueError("status must be a TaskStatus value")
        if self.detail is not None:
            _require_text(self.detail, "task detail")
        _require_aware(self.updated_at, "updated_at")
