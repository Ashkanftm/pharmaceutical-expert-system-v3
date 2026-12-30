"""Use cases for recording evidence, claims, and bounded assessments."""

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import datetime
from typing import Protocol, TypeVar

from pharma_expert.domain import (
    Assessment,
    AssessmentOutcome,
    AssessmentStatus,
    Claim,
    ClaimStatus,
    Evidence,
    EvidenceClaimRelationship,
    EvidenceConflict,
    EvidenceStatus,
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
    def supersede_evidence(self, evidence: Evidence) -> None: ...
    def retract_evidence(self, evidence_id: str) -> Evidence: ...
    def list_evidence(self) -> tuple[Evidence, ...]: ...
    def get_claims_for_evidence(self, evidence_id: str) -> tuple[Claim, ...]: ...
    def mark_evidence_superseded(self, evidence_id: str) -> Evidence: ...
    def add_claim(self, claim: Claim) -> None: ...
    def add_current_claim(self, claim: Claim) -> None: ...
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

    @contextmanager
    def transaction(self) -> Iterator[AssessmentRepository]:
        before = (self.evidence.copy(), self.claims.copy(), self.assessments.copy())
        try:
            yield self
        except BaseException:
            self.evidence, self.claims, self.assessments = before
            raise

    def get_evidence(self, evidence_id: str) -> Evidence | None:
        return self.evidence.get(evidence_id)

    def list_evidence(self) -> tuple[Evidence, ...]:
        return tuple(self.evidence[key] for key in sorted(self.evidence))

    def list_assessments(self) -> tuple[Assessment, ...]:
        return tuple(self.assessments[key] for key in sorted(self.assessments))

    def get_claims_for_evidence(self, evidence_id: str) -> tuple[Claim, ...]:
        return tuple(
            claim for claim in self.claims.values() if evidence_id in claim.evidence_ids
        )

    def get_assessments_for_claim(self, claim_id: str) -> tuple[Assessment, ...]:
        return tuple(
            assessment
            for assessment in self.assessments.values()
            if assessment.claim_id == claim_id
        )

    def update_evidence(self, evidence: Evidence) -> None:
        if evidence.id not in self.evidence:
            raise RecordNotFoundError(f"evidence '{evidence.id}' does not exist")
        self.evidence[evidence.id] = evidence

    def mark_evidence_superseded(self, evidence_id: str) -> Evidence:
        evidence = self.evidence.get(evidence_id)
        if evidence is None:
            raise RecordNotFoundError(f"evidence '{evidence_id}' does not exist")
        if evidence.status in {EvidenceStatus.SUPERSEDED, EvidenceStatus.RETRACTED}:
            raise ValueError("evidence is already inactive")
        superseded = Evidence(
            evidence.id,
            evidence.kind,
            evidence.summary,
            evidence.provenance,
            evidence.recorded_at,
            EvidenceStatus.SUPERSEDED,
            evidence.supersedes_evidence_id,
        )
        self.evidence[evidence_id] = superseded
        return superseded

    def retract_evidence(self, evidence_id: str) -> Evidence:
        evidence = self.evidence.get(evidence_id)
        if evidence is None:
            raise RecordNotFoundError(f"evidence '{evidence_id}' does not exist")
        if evidence.status in {EvidenceStatus.RETRACTED, EvidenceStatus.SUPERSEDED}:
            raise ValueError("only non-superseded evidence can be retracted")
        retracted = Evidence(
            evidence.id,
            evidence.kind,
            evidence.summary,
            evidence.provenance,
            evidence.recorded_at,
            EvidenceStatus.RETRACTED,
            evidence.supersedes_evidence_id,
        )
        self.evidence[evidence_id] = retracted
        return retracted

    def supersede_evidence(self, evidence: Evidence) -> None:
        parent_id = evidence.supersedes_evidence_id
        if parent_id is None:
            raise ValueError("corrected evidence must identify its parent")
        if evidence.id in self.evidence:
            raise DuplicateRecordError(f"evidence '{evidence.id}' already exists")
        previous = self.evidence.get(parent_id)
        if previous is None:
            raise RecordNotFoundError(f"evidence '{parent_id}' does not exist")
        if evidence.kind is not previous.kind:
            raise ValueError("corrected evidence must retain the parent evidence kind")
        if evidence.provenance.source_uri != previous.provenance.source_uri:
            raise ValueError(
                "corrected evidence must retain the parent source identity"
            )
        if previous.provenance.source_version == evidence.provenance.source_version:
            raise ValueError(
                "corrected evidence must identify a distinct source version"
            )
        if previous.status in {EvidenceStatus.SUPERSEDED, EvidenceStatus.RETRACTED}:
            raise ValueError(
                "evidence cannot supersede a superseded or retracted record"
            )
        self.evidence[parent_id] = Evidence(
            previous.id,
            previous.kind,
            previous.summary,
            previous.provenance,
            previous.recorded_at,
            EvidenceStatus.SUPERSEDED,
            previous.supersedes_evidence_id,
        )
        self.evidence[evidence.id] = evidence

    def add_current_claim(self, claim: Claim) -> None:
        unavailable = tuple(
            evidence_id
            for evidence_id in claim.evidence_ids
            if (evidence := self.evidence.get(evidence_id)) is None
            or evidence.status in {EvidenceStatus.RETRACTED, EvidenceStatus.SUPERSEDED}
        )
        if unavailable:
            raise ValueError(
                "missing, retracted, or superseded evidence cannot support a new claim: "
                + ", ".join(unavailable)
            )
        self.add_claim(claim)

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
        if evidence.supersedes_evidence_id is not None:
            previous = self._repository.get_evidence(evidence.supersedes_evidence_id)
            if previous is None:
                raise RecordNotFoundError(
                    f"evidence '{evidence.supersedes_evidence_id}' does not exist"
                )
            if previous.status in {EvidenceStatus.SUPERSEDED, EvidenceStatus.RETRACTED}:
                raise ValueError(
                    "evidence cannot supersede a superseded or retracted record"
                )
            if evidence.status is EvidenceStatus.CORRECTED:
                self._repository.supersede_evidence(evidence)
                return evidence
        self._repository.add_evidence(evidence)
        return evidence

    def get_evidence(self, evidence_id: str) -> Evidence | None:
        return self._repository.get_evidence(evidence_id)

    def list_evidence(self) -> tuple[Evidence, ...]:
        return self._repository.list_evidence()

    def get_claims_for_evidence(self, evidence_id: str) -> tuple[Claim, ...]:
        return self._repository.get_claims_for_evidence(evidence_id)

    def mark_evidence_superseded(self, evidence_id: str) -> Evidence:
        return self._repository.mark_evidence_superseded(evidence_id)

    def retract_evidence(self, evidence_id: str) -> Evidence:
        return self._repository.retract_evidence(evidence_id)

    def submit_claim(
        self,
        claim_id: str,
        statement: str,
        relationships: tuple[EvidenceClaimRelationship, ...],
    ) -> Claim:
        evidence_ids = tuple(item.evidence_id for item in relationships)
        if not evidence_ids:
            raise ValueError(
                "a submitted claim must reference at least one evidence record"
            )
        self._require_evidence(evidence_ids)
        unavailable = tuple(
            evidence_id
            for evidence_id in evidence_ids
            if (evidence := self._repository.get_evidence(evidence_id)) is not None
            and evidence.status in {EvidenceStatus.RETRACTED, EvidenceStatus.SUPERSEDED}
        )
        if unavailable:
            raise ValueError(
                "retracted or superseded evidence cannot support a new claim: "
                + ", ".join(unavailable)
            )
        if any(item.claim_id != claim_id for item in relationships):
            raise ValueError("relationship claim id must match the submitted claim")
        claim = Claim(
            claim_id, statement, evidence_ids, relationships, ClaimStatus.UNDER_REVIEW
        )
        add_current_claim = getattr(self._repository, "add_current_claim", None)
        if add_current_claim is not None:
            add_current_claim(claim)
        else:
            self._repository.add_claim(claim)
        return claim

    def create_assessment(
        self,
        claim_id: str,
        *,
        outcome: AssessmentOutcome,
        uncertainty: UncertaintyLevel,
        rationale: str,
        assessed_evidence_ids: tuple[str, ...],
        conflicts: tuple[EvidenceConflict, ...] = (),
    ) -> Assessment:
        return self.submit_assessment(
            claim_id,
            outcome=outcome,
            uncertainty=uncertainty,
            rationale=rationale,
            assessed_evidence_ids=assessed_evidence_ids,
            conflicts=conflicts,
        )

    def submit_assessment(
        self,
        claim_id: str,
        *,
        outcome: AssessmentOutcome,
        uncertainty: UncertaintyLevel,
        rationale: str,
        assessed_evidence_ids: tuple[str, ...],
        conflicts: tuple[EvidenceConflict, ...] = (),
    ) -> Assessment:
        transaction_factory = getattr(self._repository, "transaction", None)
        if transaction_factory is None:
            return self.assess_claim(
                claim_id,
                outcome=outcome,
                uncertainty=uncertainty,
                rationale=rationale,
                assessed_evidence_ids=assessed_evidence_ids,
                conflicts=conflicts,
            )
        with transaction_factory() as repository:
            workflow = AssessmentWorkflow(
                repository, clock=self._clock, id_factory=self._id_factory
            )
            return workflow.assess_claim(
                claim_id,
                outcome=outcome,
                uncertainty=uncertainty,
                rationale=rationale,
                assessed_evidence_ids=assessed_evidence_ids,
                conflicts=conflicts,
            )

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
        unavailable = tuple(
            item
            for item in assessed_evidence_ids
            if (evidence := self._repository.get_evidence(item)) is not None
            and evidence.status in {EvidenceStatus.RETRACTED, EvidenceStatus.SUPERSEDED}
        )
        if unavailable:
            raise ValueError(
                "superseded or retracted evidence cannot support a new assessment: "
                + ", ".join(unavailable)
            )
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
