"""Versioned FastAPI transport for the local assessment workflow."""

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from pharma_expert.api.assessment_api import RequestValidationError
from pharma_expert.api.local_assessment import assess_local_request
from pharma_expert.application import WorkflowError
from pharma_expert.composition import LocalAssessmentRuntime, compose_local_assessment


class StrictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EvidenceRequest(StrictRequest):
    id: str
    kind: str
    summary: str
    provenance: dict[str, Any]
    recorded_at: str


class ClaimRequest(StrictRequest):
    id: str
    statement: str
    evidence_ids: list[str]


class AssessmentRequest(StrictRequest):
    outcome: str
    uncertainty: str
    rationale: str
    assessed_evidence_ids: list[str]
    conflicts: list[dict[str, Any]] = Field(default_factory=list)


class LocalAssessmentRequest(StrictRequest):
    evidence: list[EvidenceRequest]
    claim: ClaimRequest
    assessment: AssessmentRequest


def create_app(runtime: LocalAssessmentRuntime | None = None) -> FastAPI:
    runtime = runtime or compose_local_assessment(None)
    application = FastAPI(title="Pharma Expert API", version="1.0.0")

    @application.get("/api/v1/status")
    def status() -> dict[str, str]:
        return {
            "api_version": "v1",
            "database_decision": "postgresql_canonical",
            "runtime_storage": "sqlite_or_memory",
            "postgresql_runtime": "not_configured",
        }

    @application.post("/api/v1/assessments")
    def create_assessment(request: LocalAssessmentRequest) -> dict[str, Any]:
        try:
            return assess_local_request(
                request.model_dump(),
                repository_factory=runtime.repository_factory,
                storage_mode=runtime.storage_mode,
            )
        except (RequestValidationError, WorkflowError, ValueError) as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

    return application


app = create_app()
