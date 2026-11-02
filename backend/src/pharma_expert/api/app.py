"""Versioned FastAPI transport for the local assessment workflow."""

import contextvars
import json
import logging
import re
import time
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError as FastAPIRequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from pharma_expert.api.assessment_api import RequestValidationError
from pharma_expert.api.local_assessment import assess_local_request
from pharma_expert.application import WorkflowError
from pharma_expert.application.scientific_review import review_scientific_record
from pharma_expert.infrastructure.scientific_record_codec import decode_scientific_record
from pharma_expert.composition import (
    LocalAssessmentRuntime,
    compose_local_assessment,
    configure_runtime,
    load_settings,
)

logger = logging.getLogger("pharma_expert.api")
request_id_context: contextvars.ContextVar[str] = contextvars.ContextVar(
    "request_id", default=""
)
_SAFE_REQUEST_ID = re.compile(r"[A-Za-z0-9._:-]{1,128}\Z")


class StrictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EvidenceRequest(StrictRequest):
    id: str
    kind: str
    summary: str
    provenance: dict[str, Any]
    recorded_at: str


class EvidenceRelationshipRequest(StrictRequest):
    evidence_id: str
    relationship: str


class ClaimRequest(StrictRequest):
    id: str
    statement: str
    relationships: list[EvidenceRelationshipRequest]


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


class ScientificReviewRequest(StrictRequest):
    record: dict[str, Any]
    required_inputs: list[str] = Field(max_length=100)


def create_app(runtime: LocalAssessmentRuntime | None = None) -> FastAPI:
    if runtime is None:
        settings = load_settings()
        configure_runtime(settings)
        runtime = compose_local_assessment(settings.database_path)
    application = FastAPI(title="Pharma Expert API", version="1.0.0")
    application.state.runtime = runtime
    application.state.ready = True

    @application.middleware("http")
    async def request_context(request: Request, call_next: Any) -> Any:
        candidate = request.headers.get("x-request-id", "")
        request_id = (
            candidate if _SAFE_REQUEST_ID.fullmatch(candidate) else uuid.uuid4().hex
        )
        request.state.request_id = request_id
        token = request_id_context.set(request_id)
        start = time.perf_counter()
        request.state.request_start = start
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            logger.info(
                "http_request",
                extra={
                    "context": {
                        "request_id": request_id,
                        "method": request.method,
                        "path": request.url.path,
                        "status": response.status_code,
                        "duration_ms": round((time.perf_counter() - start) * 1000, 2),
                    }
                },
            )
            return response
        finally:
            request_id_context.reset(token)

    @application.exception_handler(FastAPIRequestValidationError)
    async def validation_error(
        request: Request, error: FastAPIRequestValidationError
    ) -> JSONResponse:
        del error
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "invalid_request",
                    "message": "Request validation failed.",
                    "request_id": getattr(request.state, "request_id", ""),
                }
            },
        )

    @application.exception_handler(StarletteHTTPException)
    async def http_error(
        request: Request, error: StarletteHTTPException
    ) -> JSONResponse:
        code = {404: "not_found", 405: "method_not_allowed"}.get(
            error.status_code, "http_error"
        )
        message = (
            "Resource not found."
            if error.status_code == 404
            else "Request could not be completed."
        )
        return JSONResponse(
            status_code=error.status_code,
            content={
                "error": {
                    "code": code,
                    "message": message,
                    "request_id": getattr(request.state, "request_id", ""),
                }
            },
            headers=error.headers,
        )

    @application.exception_handler(Exception)
    async def internal_error(request: Request, error: Exception) -> JSONResponse:
        del error
        request_id = getattr(request.state, "request_id", "")
        logger.error(
            "request_failed",
            extra={
                "context": {
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status": 500,
                    "duration_ms": round(
                        (time.perf_counter() - request.state.request_start) * 1000, 2
                    ),
                }
            },
        )
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "internal_error",
                    "message": "The request could not be completed.",
                    "request_id": request_id,
                }
            },
            headers={"X-Request-ID": request_id},
        )

    @application.get("/health/live")
    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "alive"}

    @application.get("/health/ready")
    @application.get("/ready")
    def readiness() -> Any:
        if not application.state.ready or application.state.runtime is None:
            return JSONResponse(status_code=503, content={"status": "not_ready"})
        return {"status": "ready"}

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
            if not application.state.ready:
                raise HTTPException(status_code=503, detail="Application is not ready.")
            return assess_local_request(
                request.model_dump(),
                repository_factory=runtime.repository_factory,
                storage_mode=runtime.storage_mode,
            )
        except (RequestValidationError, WorkflowError, ValueError) as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

    @application.post("/api/v1/scientific-records/review")
    def review_record(request: ScientificReviewRequest) -> dict[str, Any]:
        if not application.state.ready:
            raise HTTPException(status_code=503, detail="Application is not ready.")
        try:
            record = decode_scientific_record(json.dumps(request.record))
            return review_scientific_record(record, request.required_inputs)
        except (KeyError, TypeError, ValueError, AttributeError, ArithmeticError) as error:
            raise HTTPException(status_code=400, detail="Invalid scientific record.") from error

    return application


def __getattr__(name: str) -> Any:
    if name == "app":
        return create_app()
    raise AttributeError(name)
