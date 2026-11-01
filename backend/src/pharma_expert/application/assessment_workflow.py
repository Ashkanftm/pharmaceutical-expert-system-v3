"""Use cases for recording evidence, claims, and bounded assessments."""

from collections.abc import Callable
from datetime import datetime
from typing import Protocol, TypeVar

from pharma_expert.domain import (
    Assessment,
    AssessmentOutcome,
    AssessmentStatus,
    Claim,
    ClaimStatus,
    Evidence,
    EvidenceConflict,
    EvidenceClaimRelationship,
    UncertaintyLevel,
)


class WorkflowError(Exception):
    """Base class for expected workflow failures."""


class DuplicateRecordError(WorkflowError):
    pass


class RecordNotFoundError(WorkflowError):
    pass


Record = TypeVar("Record")


class AssessmentRepository(Protocol):
    def add_evidence(self, evidence: Evidence) -> None: ...
    def get_evidence(self, evidence_id: str) -> Evidence | None: ...
    def add_claim(self, claim: Claim) -> None: ...
    def get_claim(self, claim_id: str) -> Claim | None: ...
    def add_assessment(self, assessment: Assessment) -> None: ...


class InMemoryAssessmentRepository:
    """In-memory adapter for local execution and deterministic tests."""

    def __init__(self) -> None:
        self.evidence: dict[str, Evidence] = {}
        self.claims: dict[str, Claim] = {}
        self.assessments: dict[str, Assessment] = {}

    def add_evidence(self, evidence: Evidence) -> None:
        self._add_unique(self.evidence, evidence.id, evidence, "evidence")

    def get_evidence(self, evidence_id: str) -> Evidence | None:
        return self.evidence.get(evidence_id)

    def add_claim(self, claim: Claim) -> None:
        self._add_unique(self.claims, claim.id, claim, "claim")

    def get_claim(self, claim_id: str) -> Claim | None:
        return self.claims.get(claim_id)

    def add_assessment(self, assessment: Assessment) -> None:
        self._add_unique(self.assessments, assessment.id, assessment, "assessment")

    @staticmethod
    def _add_unique(
        records: dict[str, Record], record_id: str, record: Record, kind: str
    ) -> None:
        if record_id in records:
            raise DuplicateRecordError(f"{kind} '{record_id}' already exists")
        records[record_id] = record


class AssessmentWorkflow:
    def __init__(
        self,
        repository: AssessmentRepository,
        *,
        clock: Callable[[], datetime],
        id_factory: Callable[[], str],
    ) -> None:
        self._repository = repository
        self._clock = clock
        self._id_factory = id_factory

    def register_evidence(self, evidence: Evidence) -> Evidence:
        self._repository.add_evidence(evidence)
        return evidence

    def submit_claim(
        self, claim_id: str, statement: str,
        relationships: tuple[EvidenceClaimRelationship, ...]
    ) -> Claim:
        evidence_ids = tuple(item.evidence_id for item in relationships)
        if not evidence_ids:
            raise ValueError(
                "a submitted claim must reference at least one evidence record"
            )
        self._require_evidence(evidence_ids)
        if any(item.claim_id != claim_id for item in relationships):
            raise ValueError("relationship claim id must match the submitted claim")
        claim = Claim(
            claim_id, statement, evidence_ids, relationships, ClaimStatus.UNDER_REVIEW
        )
        self._repository.add_claim(claim)
        return claim

    def assess_claim(
        self,
        claim_id: str,
        *,
        outcome: AssessmentOutcome,
        uncertainty: UncertaintyLevel,
        rationale: str,
        assessed_evidence_ids: tuple[str, ...],
        conflicts: tuple[EvidenceConflict, ...] = (),
    ) -> Assessment:
        claim = self._repository.get_claim(claim_id)
        if claim is None:
            raise RecordNotFoundError(f"claim '{claim_id}' does not exist")
        if not assessed_evidence_ids:
            raise ValueError(
                "an assessment must reference at least one evidence record"
            )
        self._require_evidence(assessed_evidence_ids)
        if not set(assessed_evidence_ids).issubset(claim.evidence_ids):
            raise ValueError("assessed evidence must be linked to the claim")
        status = (
            AssessmentStatus.INCONCLUSIVE
            if outcome is AssessmentOutcome.INSUFFICIENT_EVIDENCE
            else AssessmentStatus.COMPLETED
        )
        assessment = Assessment(
            id=self._id_factory(),
            claim_id=claim_id,
            status=status,
            outcome=outcome,
            uncertainty=uncertainty,
            rationale=rationale,
            assessed_evidence_ids=assessed_evidence_ids,
            conflicts=conflicts,
            updated_at=self._clock(),
        )
        self._repository.add_assessment(assessment)
        return assessment

    def _require_evidence(self, evidence_ids: tuple[str, ...]) -> None:
        missing = [
            item for item in evidence_ids if self._repository.get_evidence(item) is None
        ]
        if missing:
            raise RecordNotFoundError(f"evidence not found: {', '.join(missing)}")
