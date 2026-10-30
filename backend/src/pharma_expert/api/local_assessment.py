"""One-request, non-clinical assessment using temporary in-memory records."""

from collections.abc import Callable
from contextlib import AbstractContextManager
from datetime import UTC, datetime
from typing import Any, Protocol, cast
from uuid import uuid4

from pharma_expert.api.assessment_api import AssessmentApi, RequestValidationError
from pharma_expert.application import (
    AssessmentRepository,
    AssessmentWorkflow,
    InMemoryAssessmentRepository,
    WorkflowError,
)

NOTICE = "Educational, non-clinical record. Evidence links do not establish scientific or clinical validity."


RepositoryFactory = Callable[[], AssessmentRepository]


class TransactionFactory(Protocol):
    def __call__(self) -> AbstractContextManager[AssessmentRepository]: ...


def assess_local_request(
    payload: dict[str, Any],
    *,
    repository_factory: RepositoryFactory = InMemoryAssessmentRepository,
    storage_mode: str | None = None,
) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise RequestValidationError("request must be an object")
    allowed = {"evidence", "claim", "assessment"}
    if set(payload) != allowed:
        raise RequestValidationError(
            "request must contain evidence, claim, and assessment only"
        )
    evidence_payloads = payload["evidence"]
    if (
        not isinstance(evidence_payloads, list)
        or not evidence_payloads
        or len(evidence_payloads) > 10
    ):
        raise RequestValidationError("evidence must contain 1 to 10 records")
    if any(not isinstance(item, dict) for item in evidence_payloads):
        raise RequestValidationError("each evidence record must be an object")
    evidence_payloads = cast(list[dict[str, Any]], evidence_payloads)
    if not isinstance(payload["claim"], dict) or not isinstance(
        payload["assessment"], dict
    ):
        raise RequestValidationError("claim and assessment must be objects")
    payload["claim"] = cast(dict[str, Any], payload["claim"])
    payload["assessment"] = cast(dict[str, Any], payload["assessment"])
    repository = repository_factory()
    transaction_factory = getattr(repository, "transaction", None)
    if transaction_factory is not None:
        transaction: TransactionFactory = transaction_factory
        with transaction() as transactional_repository:
            return _record_assessment(
                payload,
                evidence_payloads,
                transactional_repository,
                storage_mode,
                repository_factory,
            )
    return _record_assessment(
        payload, evidence_payloads, repository, storage_mode, repository_factory
    )


def _record_assessment(
    payload: dict[str, Any],
    evidence_payloads: list[dict[str, Any]],
    repository: AssessmentRepository,
    storage_mode: str | None,
    repository_factory: RepositoryFactory,
) -> dict[str, Any]:
    workflow = AssessmentWorkflow(
        repository,
        clock=lambda: datetime.now(UTC),
        id_factory=lambda: str(uuid4()),
    )
    api = AssessmentApi(workflow)
    try:
        evidence = [api.create_evidence(item) for item in evidence_payloads]
        claim = api.create_claim(payload["claim"])
        assessment = api.create_assessment(claim["id"], payload["assessment"])
    except (KeyError, TypeError, ValueError, WorkflowError) as error:
        raise RequestValidationError(str(error)) from error
    return {
        "claim": claim,
        "evidence": evidence,
        "assessment": assessment,
        "notice": NOTICE,
        "storage": storage_mode
        or (
            "temporary_request_only"
            if repository_factory is InMemoryAssessmentRepository
            else "persistent_local_file"
        ),
        "substantiation": "not_validated",
    }
