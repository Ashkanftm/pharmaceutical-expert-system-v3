"""Versioned FastAPI transport for the local assessment workflow."""

import base64
import binascii
import contextvars
import json
import logging
import re
import time
import uuid
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any, cast

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError as FastAPIRequestValidationError
from fastapi.responses import JSONResponse
from pydantic import AliasChoices, BaseModel, ConfigDict, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from pharma_expert.api.assessment_api import RequestValidationError
from pharma_expert.api.local_assessment import assess_local_request
from pharma_expert.application import (
    CapabilityNotExecutableError,
    CapabilityNotFoundError,
    CapabilityOperationNotSupportedError,
    DuplicateRecordError,
    ProfessorCommand,
    ProfessorDataClass,
    ProtectedDataOperationDeniedError,
    RecordNotFoundError,
    StorageUnavailableError,
    TaskNode,
    TaskPlanRequest,
    WorkflowError,
)
from pharma_expert.application.authorization import (
    AuthorizationOutcome,
    AuthorizationPort,
    AuthorizationRequest,
    DenyAllAuthorization,
)
from pharma_expert.application.evidence_qualification import qualify_evidence_candidate
from pharma_expert.application.scientific_review import review_scientific_record
from pharma_expert.composition import (
    LocalAssessmentRuntime,
    compose_local_assessment,
    compose_professor,
    configure_runtime,
    load_settings,
)
from pharma_expert.domain.models import (
    Claim,
    ClaimStatus,
    Evidence,
    EvidenceClaimRelationship,
    EvidenceConflict,
    EvidenceKind,
    EvidenceRelationshipType,
    EvidenceStatus,
    Provenance,
)
from pharma_expert.infrastructure.scientific_record_codec import (
    decode_scientific_record,
)
from pharma_expert.integrations import (
    LocalSourceRegistry,
    PatientSourceProcessingDisabledError,
    SourceVersionConflictError,
    ingest_local_pdf,
    ingest_local_text,
    retrieve_local_chunks,
)
from pharma_expert.integrations.local_source import IngestedSource
from pharma_expert.integrations.source_registry import (
    SourceIngestionEvent,
    SourcePersistence,
)

logger = logging.getLogger("pharma_expert.api")
request_id_context: contextvars.ContextVar[str] = contextvars.ContextVar(
    "request_id", default=""
)
_SAFE_REQUEST_ID = re.compile(r"[A-Za-z0-9._:-]{1,128}\Z")
_MAX_REQUEST_BYTES = 1_048_576

ASGIMessage = dict[str, Any]
ASGIReceive = Callable[[], Awaitable[ASGIMessage]]
ASGISend = Callable[[ASGIMessage], Awaitable[None]]


class _UnavailableSourcePersistence:
    def source_ingestion_state(
        self, source_id: str, version: str
    ) -> tuple[str, int] | None:
        raise StorageUnavailableError("local source storage is unavailable")

    def list_source_versions(
        self, source_id: str | None = None
    ) -> tuple[tuple[IngestedSource, str | None], ...]:
        return ()

    def list_source_events(
        self, source_id: str | None = None
    ) -> tuple[SourceIngestionEvent, ...]:
        return ()

    def persist_source_registration(
        self,
        source: IngestedSource,
        predecessor_version: str | None,
        event: SourceIngestionEvent,
    ) -> tuple[bool, str | None]:
        raise StorageUnavailableError("local source storage is unavailable")

    def append_source_event(self, event: SourceIngestionEvent) -> None:
        raise StorageUnavailableError("local source storage is unavailable")

    def source_status(self, source_id: str, version: str) -> str:
        raise StorageUnavailableError("local source storage is unavailable")

    def set_source_status(
        self, source_id: str, version: str, status: str, reason: str = ""
    ) -> None:
        raise StorageUnavailableError("local source storage is unavailable")


class RequestBodyLimitMiddleware:
    def __init__(self, app: Any, max_bytes: int) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(
        self, scope: dict[str, Any], receive: ASGIReceive, send: ASGISend
    ) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request_id = _request_id_from_scope(scope)
        declared = _content_length_from_scope(scope)
        if declared is not None and declared > self.max_bytes:
            await _send_payload_too_large(send, request_id)
            return
        consumed = 0
        exceeded = False

        async def bounded_receive() -> ASGIMessage:
            nonlocal consumed, exceeded
            message = await receive()
            if message["type"] == "http.request":
                consumed += len(message.get("body", b""))
                if consumed > self.max_bytes:
                    exceeded = True
                    return {"type": "http.disconnect"}
            return message

        async def guarded_send(message: ASGIMessage) -> None:
            if not exceeded:
                await send(message)

        await self.app(scope, bounded_receive, guarded_send)
        if exceeded:
            await _send_payload_too_large(send, request_id)


class StrictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EvidenceRequest(StrictRequest):
    id: str
    kind: str
    summary: str
    provenance: dict[str, Any]
    recorded_at: str
    status: str = "current"
    supersedes_evidence_id: str | None = None


class EvidenceRelationshipRequest(StrictRequest):
    evidence_id: str
    relationship: str
    source_locator: str | None = None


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


class ProfessorEvidenceRelationshipRequest(StrictRequest):
    evidence_id: str = Field(min_length=1, max_length=256)
    claim_id: str = Field(min_length=1, max_length=256)
    relationship: EvidenceRelationshipType
    source_locator: str | None = Field(default=None, max_length=2048)


class ProfessorClaimRequest(StrictRequest):
    id: str = Field(min_length=1, max_length=256)
    statement: str = Field(min_length=1, max_length=8192)
    evidence_ids: list[str] = Field(default_factory=list, max_length=500)
    relationships: list[ProfessorEvidenceRelationshipRequest] = Field(
        default_factory=list, max_length=500
    )
    status: ClaimStatus = ClaimStatus.DRAFT


class ProfessorProvenanceRequest(StrictRequest):
    source_title: str = Field(min_length=1, max_length=1024)
    source_uri: str = Field(min_length=1, max_length=4096)
    retrieved_at: datetime
    locator: str | None = Field(default=None, max_length=2048)
    source_version: str | None = Field(default=None, max_length=256)
    source_digest: str | None = Field(default=None, max_length=256)
    processing_context: str | None = Field(default=None, max_length=2048)


class ProfessorEvidenceRequest(StrictRequest):
    id: str = Field(min_length=1, max_length=256)
    kind: EvidenceKind
    summary: str = Field(min_length=1, max_length=8192)
    provenance: ProfessorProvenanceRequest
    recorded_at: datetime | None = None
    status: EvidenceStatus = EvidenceStatus.CURRENT
    supersedes_evidence_id: str | None = Field(default=None, max_length=256)


class ProfessorEvidenceConflictRequest(StrictRequest):
    evidence_ids: tuple[str, str]
    description: str = Field(min_length=1, max_length=8192)


class ProfessorClaimEvidenceReadinessRequest(StrictRequest):
    claim: ProfessorClaimRequest
    evidence_records: list[ProfessorEvidenceRequest] = Field(max_length=500)
    conflicts: list[ProfessorEvidenceConflictRequest] = Field(
        default_factory=list, max_length=500
    )
    source_ids: dict[str, str] = Field(default_factory=dict, max_length=500)


class ProfessorEvidenceQualificationRequest(StrictRequest):
    evidence: ProfessorEvidenceRequest
    source_id: str | None = Field(default=None, min_length=1, max_length=256)
    proposition: str = Field(min_length=1, max_length=8192)
    source_content: str | None = Field(default=None, max_length=500000)
    method_id: str | None = Field(default=None, max_length=256)
    method_description: str | None = Field(default=None, max_length=4096)
    limitations: list[str] = Field(default_factory=list, max_length=50)


class ProfessorTaskRequest(StrictRequest):
    task_id: str = Field(min_length=1, max_length=128)
    objective: str = Field(min_length=1, max_length=2048)
    capability_id: str = Field(min_length=1, max_length=128)
    operation: str = Field(min_length=1, max_length=128)
    depends_on: list[str] = Field(default_factory=list, max_length=100)
    input_refs: list[str] = Field(default_factory=list, max_length=100)
    output_refs: list[str] = Field(default_factory=list, max_length=100)
    acceptance_checks: list[str] = Field(default_factory=list, max_length=50)
    stop_condition: str = Field(min_length=1, max_length=2048)


class ProfessorPlanRequest(StrictRequest):
    request_id: str = Field(min_length=1, max_length=128)
    objective: str = Field(min_length=1, max_length=4096)
    tasks: list[ProfessorTaskRequest] = Field(min_length=1, max_length=100)


class ProfessorExecuteRequest(StrictRequest):
    command_id: str = Field(min_length=1, max_length=128)
    capability_id: str = Field(min_length=1, max_length=128)
    operation: str = Field(min_length=1, max_length=128)
    payload: dict[str, Any] = Field(default_factory=dict)
    data_class: str


class ProfessorExecutePlanRequest(ProfessorPlanRequest):
    task_payloads: dict[str, dict[str, Any]]
    data_class: str


class ScientificReviewRequest(StrictRequest):
    record: dict[str, Any]
    required_inputs: list[str] = Field(max_length=100, strict=True)


def _prepare_professor_payload(
    capability_id: str, raw_payload: dict[str, Any]
) -> dict[str, object]:
    payload: dict[str, object] = dict(raw_payload)
    if capability_id == "claim_evidence_readiness_review":
        try:
            readiness_request = ProfessorClaimEvidenceReadinessRequest.model_validate(
                raw_payload
            )
            payload = {
                "claim": Claim(
                    readiness_request.claim.id,
                    readiness_request.claim.statement,
                    tuple(readiness_request.claim.evidence_ids),
                    tuple(
                        EvidenceClaimRelationship(
                            item.evidence_id,
                            item.claim_id,
                            item.relationship,
                            item.source_locator,
                        )
                        for item in readiness_request.claim.relationships
                    ),
                    readiness_request.claim.status,
                ),
                "evidence_records": tuple(
                    Evidence(
                        item.id,
                        item.kind,
                        item.summary,
                        Provenance(
                            item.provenance.source_title,
                            item.provenance.source_uri,
                            item.provenance.retrieved_at,
                            item.provenance.locator,
                            item.provenance.source_version,
                            item.provenance.source_digest,
                            item.provenance.processing_context,
                        ),
                        item.recorded_at or datetime.now(UTC),
                        item.status,
                        item.supersedes_evidence_id,
                    )
                    for item in readiness_request.evidence_records
                ),
                "conflicts": tuple(
                    EvidenceConflict(item.evidence_ids, item.description)
                    for item in readiness_request.conflicts
                ),
                "source_ids": readiness_request.source_ids,
            }
        except (TypeError, ValueError) as error:
            raise HTTPException(
                status_code=400, detail="Invalid claim-evidence readiness payload."
            ) from error
    elif capability_id == "evidence_claim_integrity_review":
        try:
            claim_request = ProfessorClaimRequest.model_validate(payload.get("claim"))
            raw_evidence_records = payload.get("evidence_records", [])
            raw_conflicts = payload.get("conflicts", [])
            if not isinstance(raw_evidence_records, list):
                raise ValueError("evidence_records must be a list")
            if not isinstance(raw_conflicts, list):
                raise ValueError("conflicts must be a list")
            evidence_requests = [
                ProfessorEvidenceRequest.model_validate(item)
                for item in raw_evidence_records
            ]
            conflict_requests = [
                ProfessorEvidenceConflictRequest.model_validate(item)
                for item in raw_conflicts
            ]
            payload = {
                "claim": Claim(
                    claim_request.id,
                    claim_request.statement,
                    tuple(claim_request.evidence_ids),
                    tuple(
                        EvidenceClaimRelationship(
                            item.evidence_id,
                            item.claim_id,
                            item.relationship,
                            item.source_locator,
                        )
                        for item in claim_request.relationships
                    ),
                    claim_request.status,
                ),
                "evidence_records": tuple(
                    Evidence(
                        item.id,
                        item.kind,
                        item.summary,
                        Provenance(
                            item.provenance.source_title,
                            item.provenance.source_uri,
                            item.provenance.retrieved_at,
                            item.provenance.locator,
                            item.provenance.source_version,
                            item.provenance.source_digest,
                            item.provenance.processing_context,
                        ),
                        item.recorded_at or datetime.now(UTC),
                        item.status,
                        item.supersedes_evidence_id,
                    )
                    for item in evidence_requests
                ),
                "conflicts": tuple(
                    EvidenceConflict(item.evidence_ids, item.description)
                    for item in conflict_requests
                ),
            }
        except (TypeError, ValueError) as error:
            raise HTTPException(
                status_code=400, detail="Invalid evidence-integrity payload."
            ) from error
    elif capability_id == "evidence_qualification_screening":
        try:
            qualification_request = (
                ProfessorEvidenceQualificationRequest.model_validate(raw_payload)
            )
            item = qualification_request.evidence
            evidence = Evidence(
                item.id,
                item.kind,
                item.summary,
                Provenance(
                    item.provenance.source_title,
                    item.provenance.source_uri,
                    item.provenance.retrieved_at,
                    item.provenance.locator,
                    item.provenance.source_version,
                    item.provenance.source_digest,
                    item.provenance.processing_context,
                ),
                item.recorded_at or datetime.now(UTC),
                item.status,
                item.supersedes_evidence_id,
            )
            payload = {
                "evidence": evidence,
                "source_id": qualification_request.source_id,
                "proposition": qualification_request.proposition,
                "source_content": qualification_request.source_content,
                "method_id": qualification_request.method_id,
                "method_description": qualification_request.method_description,
                "limitations": tuple(qualification_request.limitations),
            }
        except (TypeError, ValueError) as error:
            raise HTTPException(
                status_code=400, detail="Invalid evidence-qualification payload."
            ) from error
    elif capability_id == "scientific_record_completeness_review":
        record_payload = payload.get("record")
        if not isinstance(record_payload, dict):
            raise HTTPException(status_code=400, detail="Invalid scientific record.")
        try:
            payload["record"] = decode_scientific_record(json.dumps(record_payload))
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            raise HTTPException(
                status_code=400, detail="Invalid scientific record."
            ) from error
    return payload


class LocalSourceSearchRequest(StrictRequest):
    source_id: str
    version: str
    acquired_at: str
    content: str | None = Field(
        default=None, max_length=_MAX_REQUEST_BYTES, strict=True
    )
    content_base64: str | None = Field(
        default=None, max_length=_MAX_REQUEST_BYTES, strict=True
    )
    query: str
    limit: int = Field(default=10, ge=1, le=100, strict=True)
    media_type: str = Field(default="text/plain", strict=True)
    declared_source_class: str = Field(
        default="scientific",
        strict=True,
        validation_alias=AliasChoices("declared_source_class", "source_class"),
    )


class LocalSourceRegistrationRequest(StrictRequest):
    source_id: str
    version: str
    acquired_at: str
    content: str = Field(max_length=_MAX_REQUEST_BYTES, strict=True)
    media_type: str = Field(default="text/plain", strict=True)
    declared_source_class: str = Field(
        default="scientific",
        strict=True,
        validation_alias=AliasChoices("declared_source_class", "source_class"),
    )

    @classmethod
    def model_validate_json(cls, json_data: Any, **kwargs: Any) -> Any:
        request = super().model_validate_json(json_data, **kwargs)
        if request.media_type != "text/plain":
            raise ValueError(
                "The HTTP source-registration endpoint accepts text/plain only."
            )
        return request


class SourceWithdrawalRequest(StrictRequest):
    reason: str = Field(default="", max_length=2048, strict=True)


class RegisteredSourceSearchRequest(StrictRequest):
    source_id: str
    version: str
    query: str
    limit: int = Field(default=10, ge=1, le=100, strict=True)


def create_app(
    runtime: LocalAssessmentRuntime | None = None,
    authorization_port: AuthorizationPort | None = None,
) -> FastAPI:
    if runtime is None:
        settings = load_settings()
        configure_runtime(settings)
        runtime = compose_local_assessment(settings.database_path)
    application = FastAPI(title="Pharma Expert API", version="1.0.0")
    application.add_middleware(RequestBodyLimitMiddleware, max_bytes=_MAX_REQUEST_BYTES)
    application.state.runtime = runtime
    application.state.ready = True
    unavailable_persistence: _UnavailableSourcePersistence | None = None
    persistence: SourcePersistence | None = None
    if runtime.storage_mode == "persistent_local_file":
        try:
            repository = runtime.repository_factory()
            if not all(
                callable(getattr(repository, method, None))
                for method in (
                    "list_source_versions",
                    "list_source_events",
                    "persist_source_registration",
                    "append_source_event",
                    "source_status",
                    "set_source_status",
                )
            ):
                raise TypeError("persistent source registry adapter is unavailable")
            persistence = cast(SourcePersistence, repository)
        except StorageUnavailableError:
            unavailable_persistence = _UnavailableSourcePersistence()
    application.state.source_registry = LocalSourceRegistry(persistence)
    if unavailable_persistence is not None:
        application.state.source_registry._persistence = unavailable_persistence
    application.state.professor = compose_professor(application.state.source_registry)
    application.state.authorization = authorization_port or DenyAllAuthorization()

    def authorize_action(
        http_request: Request,
        action: str,
        resource_type: str,
        resource_id: str,
        capability_id: str,
    ) -> None:
        decision = application.state.authorization.authorize(
            AuthorizationRequest(
                http_request.state.request_id,
                getattr(http_request.state, "principal_id", None),
                getattr(http_request.state, "authentication_mechanism", None),
                action,
                resource_type,
                resource_id,
                capability_id,
                None,
            )
        )
        if decision.outcome is not AuthorizationOutcome.PERMIT:
            raise HTTPException(
                status_code=403,
                detail={
                    "code": decision.reason_code,
                    "message": decision.message,
                    "decision_id": decision.decision_id,
                    "policy_version": decision.policy_version,
                },
            )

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
            content=_error_payload(
                "invalid_request",
                "Request validation failed.",
                getattr(request.state, "request_id", ""),
                retryable=False,
            ),
        )

    @application.exception_handler(StarletteHTTPException)
    async def http_error(
        request: Request, error: StarletteHTTPException
    ) -> JSONResponse:
        code = {
            400: "invalid_request",
            409: "conflict",
            404: "not_found",
            405: "method_not_allowed",
            503: "dependency_unavailable",
        }.get(error.status_code, "http_error")
        messages = {
            409: "A record with the supplied identifier already exists.",
            404: "Resource not found.",
            405: "Method not allowed.",
            503: "A required local dependency is unavailable.",
        }
        detail_value: object = error.detail
        detail: dict[str, Any] = detail_value if isinstance(detail_value, dict) else {}
        if error.status_code in {403, 409} and detail.get("code"):
            code = str(detail["code"]).lower()
        message = (
            str(error.detail)
            if error.status_code == 400
            else str(detail.get("message"))
            if error.status_code in {403, 409} and detail.get("message")
            else messages.get(error.status_code, "Request could not be completed.")
        )
        retryable = error.status_code == 503 or code == "source_ingestion_incomplete"
        payload = _error_payload(
            code,
            message,
            getattr(request.state, "request_id", ""),
            retryable=retryable,
        )
        if error.status_code == 403:
            payload["error"]["authorization_decision_id"] = detail.get("decision_id")
            payload["error"]["policy_version"] = detail.get("policy_version")
        if error.status_code == 409 and detail.get("next_action"):
            payload["error"]["next_action"] = detail["next_action"]
        return JSONResponse(
            status_code=error.status_code,
            content=payload,
            headers=error.headers,
        )

    @application.exception_handler(StorageUnavailableError)
    async def storage_unavailable(
        request: Request, error: StorageUnavailableError
    ) -> JSONResponse:
        del error
        request_id = getattr(request.state, "request_id", "")
        return JSONResponse(
            status_code=503,
            content=_error_payload(
                "dependency_unavailable",
                "A required local dependency is unavailable.",
                request_id,
                retryable=True,
            ),
            headers={"X-Request-ID": request_id},
        )

    @application.exception_handler(DuplicateRecordError)
    async def duplicate_record(
        request: Request, error: DuplicateRecordError
    ) -> JSONResponse:
        del error
        request_id = getattr(request.state, "request_id", "")
        return JSONResponse(
            status_code=409,
            content=_error_payload(
                "conflict",
                "A record with the supplied identifier already exists.",
                request_id,
                retryable=False,
                next_action="Use a new identifier or retrieve the existing record.",
            ),
            headers={"X-Request-ID": request_id},
        )

    @application.exception_handler(RecordNotFoundError)
    async def record_not_found(
        request: Request, error: RecordNotFoundError
    ) -> JSONResponse:
        del error
        request_id = getattr(request.state, "request_id", "")
        return JSONResponse(
            status_code=404,
            content=_error_payload(
                "not_found",
                "A referenced record does not exist.",
                request_id,
                retryable=False,
            ),
            headers={"X-Request-ID": request_id},
        )

    @application.exception_handler(PatientSourceProcessingDisabledError)
    async def patient_source_disabled(
        request: Request, error: PatientSourceProcessingDisabledError
    ) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return JSONResponse(
            status_code=403,
            content=_error_payload(
                "patient_source_disabled",
                str(error),
                request_id,
                retryable=False,
            ),
            headers={"X-Request-ID": request_id},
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
            content=_error_payload(
                "internal_error",
                "The request could not be completed.",
                request_id,
                retryable=False,
            ),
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
        storage_mode = cast(
            LocalAssessmentRuntime, application.state.runtime
        ).storage_mode
        return {
            "api_version": "v1",
            "database_decision": "postgresql_canonical",
            "runtime_storage": storage_mode,
            "postgresql_runtime": "not_configured",
        }

    @application.get("/api/v1/professor/capabilities")
    def list_professor_capabilities() -> dict[str, Any]:
        """Expose the real executable/gated capability inventory."""
        professor = application.state.professor
        return {
            "capabilities": [
                {
                    "capability_id": item.capability_id,
                    "version": item.version,
                    "title": item.title,
                    "description": item.description,
                    "state": item.state.value,
                    "operations": list(item.operations),
                    "catalog_refs": list(item.catalog_refs),
                    "limitations": list(item.limitations),
                    "requires_professional_review": item.requires_professional_review,
                    "accepts_patient_data": item.accepts_patient_data,
                    "clinical_output": item.clinical_output,
                }
                for item in professor.capabilities
            ]
        }

    @application.post("/api/v1/professor/plan")
    def plan_professor_request(request: ProfessorPlanRequest) -> dict[str, Any]:
        """Return a bounded task DAG; planning never executes its tasks."""
        try:
            plan_request = TaskPlanRequest(
                request.request_id,
                request.objective,
                tuple(
                    TaskNode(
                        task.task_id,
                        task.objective,
                        task.capability_id,
                        task.operation,
                        tuple(task.depends_on),
                        tuple(task.input_refs),
                        tuple(task.output_refs),
                        tuple(task.acceptance_checks),
                        task.stop_condition,
                    )
                    for task in request.tasks
                ),
            )
            plan = application.state.professor.plan(plan_request)
            return {
                "request_id": plan.request_id,
                "objective": plan.objective,
                "status": plan.status,
                "tasks": [
                    {
                        "task_id": item.task.task_id,
                        "objective": item.task.objective,
                        "capability_id": item.task.capability_id,
                        "operation": item.task.operation,
                        "depends_on": list(item.task.depends_on),
                        "readiness": item.readiness.value,
                        "blocked_reasons": list(item.blocked_reasons),
                    }
                    for item in plan.ordered_tasks
                ],
            }
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

    @application.post("/api/v1/professor/execute")
    def execute_professor_command(
        request: ProfessorExecuteRequest,
    ) -> dict[str, Any]:
        """Run one explicitly selected, currently executable Professor capability."""
        try:
            authorization = application.state.authorization.authorize(
                AuthorizationRequest(
                    request.command_id,
                    None,
                    None,
                    "execute",
                    "professor_capability",
                    request.capability_id,
                    request.capability_id,
                    None,
                )
            )
            if authorization.outcome is not AuthorizationOutcome.PERMIT:
                raise HTTPException(
                    status_code=403,
                    detail={
                        "code": authorization.reason_code,
                        "message": authorization.message,
                        "decision_id": authorization.decision_id,
                        "policy_version": authorization.policy_version,
                    },
                )
            try:
                data_class = ProfessorDataClass(request.data_class)
            except ValueError as error:
                raise HTTPException(
                    status_code=400, detail="Invalid data class."
                ) from error
            payload = _prepare_professor_payload(request.capability_id, request.payload)
            if request.capability_id == "claim_evidence_readiness_review":
                claim = payload.get("claim")
                evidence_records = payload.get("evidence_records")
                source_ids = payload.get("source_ids")
                if (
                    isinstance(claim, Claim)
                    and isinstance(evidence_records, tuple)
                    and isinstance(source_ids, dict)
                ):
                    qualification_reports = []
                    for evidence in evidence_records:
                        if (
                            not isinstance(evidence, Evidence)
                            or evidence.id not in claim.evidence_ids
                        ):
                            continue
                        source_id = source_ids.get(evidence.id)
                        trusted_source_id = None
                        trusted_source_status = None
                        trusted_source_digest = None
                        trusted_source_locators = None
                        if isinstance(source_id, str):
                            source_version = evidence.provenance.source_version
                            registration = (
                                application.state.source_registry.registration(
                                    source_id, source_version
                                )
                                if source_version is not None
                                else None
                            )
                            trusted_source_id = source_id
                            trusted_source_status = (
                                registration.status
                                if registration is not None
                                else "not_found"
                            )
                            trusted_source_digest = (
                                registration.source.artifact.sha256
                                if registration is not None
                                else None
                            )
                            trusted_source_locators = (
                                tuple(
                                    chunk.locator
                                    for chunk in registration.source.chunks
                                )
                                if registration is not None
                                else ()
                            )
                        qualification_reports.append(
                            qualify_evidence_candidate(
                                evidence,
                                claim.statement,
                                trusted_source_id=trusted_source_id,
                                trusted_source_status=trusted_source_status,
                                trusted_source_digest=trusted_source_digest,
                                trusted_source_locators=trusted_source_locators,
                            )
                        )
                    payload["qualification_reports"] = tuple(qualification_reports)
            if request.capability_id == "evidence_qualification_screening":
                evidence = payload.get("evidence")
                source_id = payload.get("source_id")
                if isinstance(evidence, Evidence) and isinstance(source_id, str):
                    source_version = evidence.provenance.source_version
                    registration = (
                        application.state.source_registry.registration(
                            source_id, source_version
                        )
                        if source_version is not None
                        else None
                    )
                    payload["trusted_source_id"] = source_id
                    payload["trusted_source_status"] = (
                        registration.status if registration is not None else "not_found"
                    )
                    payload["trusted_source_digest"] = (
                        registration.source.artifact.sha256
                        if registration is not None
                        else None
                    )
                    payload["trusted_source_locators"] = (
                        tuple(chunk.locator for chunk in registration.source.chunks)
                        if registration is not None
                        else ()
                    )
            command = ProfessorCommand(
                command_id=request.command_id,
                capability_id=request.capability_id,
                operation=request.operation,
                payload=payload,
                data_class=data_class,
            )
            result = application.state.professor.execute(command)
            return {
                "command_id": result.command_id,
                "authorization_decision_id": authorization.decision_id,
                "capability_id": result.capability_id,
                "capability_version": result.capability_version,
                "status": result.status,
                "result": result.result,
                "limitations": list(result.limitations),
                "professional_review_required": result.professional_review_required,
            }
        except StorageUnavailableError as error:
            raise HTTPException(
                status_code=503, detail="Local source storage is unavailable."
            ) from error
        except CapabilityNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        except (
            CapabilityNotExecutableError,
            CapabilityOperationNotSupportedError,
            ProtectedDataOperationDeniedError,
        ) as error:
            raise HTTPException(status_code=403, detail=str(error)) from error
        except (TypeError, ValueError) as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

    @application.post("/api/v1/professor/execute-plan")
    def execute_professor_plan(
        request: ProfessorExecutePlanRequest,
    ) -> dict[str, Any]:
        """Execute a bounded capability DAG with dependency-aware partial results."""
        try:
            data_class = ProfessorDataClass(request.data_class)
        except ValueError as error:
            raise HTTPException(
                status_code=400, detail="Invalid data class."
            ) from error
        try:
            plan_request = TaskPlanRequest(
                request.request_id,
                request.objective,
                tuple(
                    TaskNode(
                        task.task_id,
                        task.objective,
                        task.capability_id,
                        task.operation,
                        tuple(task.depends_on),
                        tuple(task.input_refs),
                        tuple(task.output_refs),
                        tuple(task.acceptance_checks),
                        task.stop_condition,
                    )
                    for task in request.tasks
                ),
            )
            professor = application.state.professor
            plan = professor.plan(plan_request)
            ready_tasks = {
                item.task.task_id: item.task
                for item in plan.ordered_tasks
                if item.readiness.value == "ready"
            }
            if set(request.task_payloads) != set(ready_tasks):
                raise ValueError(
                    "task_payloads must contain exactly the ready task IDs"
                )
            authorization_decisions = []
            for task_id, task in ready_tasks.items():
                authorization = application.state.authorization.authorize(
                    AuthorizationRequest(
                        request.request_id,
                        None,
                        None,
                        task.operation,
                        "professor_capability",
                        task.capability_id,
                        task.capability_id,
                        None,
                    )
                )
                if authorization.outcome is not AuthorizationOutcome.PERMIT:
                    raise HTTPException(
                        status_code=403,
                        detail={
                            "code": authorization.reason_code,
                            "message": authorization.message,
                            "decision_id": authorization.decision_id,
                            "policy_version": authorization.policy_version,
                        },
                    )
                authorization_decisions.append(
                    {
                        "task_id": task_id,
                        "decision_id": authorization.decision_id,
                        "policy_version": authorization.policy_version,
                    }
                )
            task_payloads = {
                task_id: _prepare_professor_payload(
                    task.capability_id, request.task_payloads[task_id]
                )
                for task_id, task in ready_tasks.items()
            }
            report = professor.execute_plan(plan, task_payloads, data_class)
            return {
                "request_id": report.request_id,
                "authorization_decisions": authorization_decisions,
                "status": report.status.value,
                "acceptance_checks_evaluated": report.acceptance_checks_evaluated,
                "tasks": [
                    {
                        "task_id": item.task_id,
                        "status": item.status.value,
                        "capability_id": (
                            item.response.capability_id if item.response else None
                        ),
                        "capability_version": (
                            item.response.capability_version if item.response else None
                        ),
                        "result": item.response.result if item.response else None,
                        "limitations": (
                            list(item.response.limitations) if item.response else []
                        ),
                        "error_code": item.error_code,
                        "error_message": item.error_message,
                    }
                    for item in report.items
                ],
            }
        except CapabilityNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        except (
            CapabilityNotExecutableError,
            CapabilityOperationNotSupportedError,
            ProtectedDataOperationDeniedError,
        ) as error:
            raise HTTPException(status_code=403, detail=str(error)) from error
        except (TypeError, ValueError) as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

    @application.post("/api/v1/assessments")
    def create_assessment(
        request: LocalAssessmentRequest, http_request: Request
    ) -> dict[str, Any]:
        authorize_action(
            http_request,
            "protected_change",
            "claim_assessment",
            str(request.claim.get("id", "unidentified")),
            "assessment_workflow",
        )
        try:
            if not application.state.ready:
                raise HTTPException(status_code=503, detail="Application is not ready.")
            return assess_local_request(
                request.model_dump(),
                repository_factory=runtime.repository_factory,
                storage_mode=runtime.storage_mode,
            )
        except RequestValidationError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error
        except DuplicateRecordError as error:
            raise HTTPException(
                status_code=409,
                detail="A record with the supplied identifier already exists.",
            ) from error
        except RecordNotFoundError as error:
            raise HTTPException(
                status_code=404, detail="A referenced record does not exist."
            ) from error
        except (WorkflowError, ValueError) as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

    @application.post("/api/v1/scientific-records/review")
    def review_record(
        request: ScientificReviewRequest, http_request: Request
    ) -> dict[str, Any]:
        authorize_action(
            http_request,
            "execute",
            "scientific_record",
            str(request.record.get("id", "unidentified")),
            "scientific_record_review",
        )
        if not application.state.ready:
            raise HTTPException(status_code=503, detail="Application is not ready.")
        try:
            record = decode_scientific_record(json.dumps(request.record))
            return review_scientific_record(record, request.required_inputs)
        except (
            KeyError,
            TypeError,
            ValueError,
            AttributeError,
            ArithmeticError,
        ) as error:
            raise HTTPException(
                status_code=400, detail="Invalid scientific record."
            ) from error

    @application.post("/api/v1/sources/search")
    def search_local_source(
        request: LocalSourceSearchRequest, http_request: Request
    ) -> dict[str, Any]:
        """Search one explicitly supplied local source artifact without registering it.

        Text sources use UTF-8 content; binary PDF/DOCX sources use base64. All
        submitted bytes are processed for this request only and are not retained.
        Search matches are not qualified as evidence.
        """
        authorize_action(
            http_request,
            "execute",
            "source_registry",
            f"{request.source_id}:{request.version}",
            "source_registry",
        )
        try:
            if request.media_type in {"text/plain", "text/html"}:
                if request.content is None or request.content_base64 is not None:
                    raise ValueError(
                        "text sources require content and must not supply content_base64"
                    )
                ingest_content = request.content.encode("utf-8", errors="strict")
            elif request.media_type in {
                "application/pdf",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            }:
                if request.content_base64 is None or request.content is not None:
                    raise ValueError(
                        "binary sources require content_base64 and must not supply content"
                    )
                ingest_content = base64.b64decode(request.content_base64, validate=True)
            else:
                raise HTTPException(
                    status_code=415, detail="Unsupported local source media type."
                )
            if not ingest_content or len(ingest_content) > _MAX_REQUEST_BYTES:
                raise ValueError("source content is empty or exceeds the request limit")
            ingested = (
                ingest_local_pdf(
                    source_id=request.source_id,
                    version=request.version,
                    acquired_at=request.acquired_at,
                    content=ingest_content,
                    declared_source_class=request.declared_source_class,
                    max_bytes=_MAX_REQUEST_BYTES,
                )
                if request.media_type == "application/pdf"
                else ingest_local_text(
                    source_id=request.source_id,
                    version=request.version,
                    acquired_at=request.acquired_at,
                    content=ingest_content,
                    media_type=request.media_type,
                    declared_source_class=request.declared_source_class,
                )
            )
            result = retrieve_local_chunks(
                ingested.chunks, request.query, limit=request.limit
            )
        except (binascii.Error, UnicodeEncodeError, TypeError, ValueError) as error:
            raise HTTPException(
                status_code=400, detail="Invalid local source search request."
            ) from error
        except PatientSourceProcessingDisabledError as error:
            raise HTTPException(
                status_code=403,
                detail="Patient source processing is disabled pending verified technical controls.",
            ) from error
        return {
            "source": {
                "source_id": ingested.artifact.source_id,
                "version": ingested.artifact.version,
                "sha256": ingested.artifact.sha256,
                "byte_size": ingested.artifact.byte_size,
                "declared_source_class": ingested.artifact.declared_source_class,
                "source_class": ingested.artifact.declared_source_class,
                "source_class_verified": ingested.artifact.source_class_verified,
                "parser_version": ingested.artifact.parser_version,
                "chunk_count": len(ingested.chunks),
            },
            "retrieval": {
                "method_version": result.method_version,
                "query": result.query,
                "retrieved_at": datetime.now(UTC)
                .isoformat(timespec="microseconds")
                .replace("+00:00", "Z"),
                "hits": [
                    {
                        "chunk_id": hit.chunk_id,
                        "source_id": hit.source_id,
                        "source_version": hit.source_version,
                        "source_sha256": hit.source_sha256,
                        "parser_version": hit.parser_version,
                        "locator": hit.locator,
                        "byte_start": hit.byte_start,
                        "byte_end": hit.byte_end,
                        "text": hit.text,
                        "content_trust": "untrusted_source_data",
                        "instruction_authority": "none",
                        "matched_terms": list(hit.matched_terms),
                        "score": hit.score,
                    }
                    for hit in result.hits
                ],
                "limitation": result.limitation,
            },
            "storage": "request_only",
            "evidence_status": "not_qualified",
        }

    @application.post("/api/v1/sources")
    def register_local_source(
        request: LocalSourceRegistrationRequest, http_request: Request
    ) -> dict[str, Any]:
        """Register and retain one explicitly supplied source version in memory."""
        authorize_action(
            http_request,
            "write",
            "source_registry",
            f"{request.source_id}:{request.version}",
            "source_registry",
        )
        if request.media_type != "text/plain":
            raise HTTPException(
                status_code=415,
                detail="This HTTP endpoint accepts UTF-8 text/plain only. Use the local acquisition adapter for binary document formats.",
            )
        try:
            ingest_content = request.content.encode("utf-8", errors="strict")
            ingested = (
                ingest_local_pdf(
                    source_id=request.source_id,
                    version=request.version,
                    acquired_at=request.acquired_at,
                    content=ingest_content,
                    declared_source_class=request.declared_source_class,
                    max_bytes=_MAX_REQUEST_BYTES,
                )
                if request.media_type == "application/pdf"
                else ingest_local_text(
                    source_id=request.source_id,
                    version=request.version,
                    acquired_at=request.acquired_at,
                    content=ingest_content,
                    media_type=request.media_type,
                    declared_source_class=request.declared_source_class,
                )
            )
            registration = application.state.source_registry.register(ingested)
        except SourceVersionConflictError as error:
            raise HTTPException(
                status_code=409,
                detail="Source ID and version are already registered with different content.",
            ) from error
        except PatientSourceProcessingDisabledError as error:
            raise HTTPException(
                status_code=403,
                detail="Patient source processing is disabled pending verified technical controls.",
            ) from error
        except StorageUnavailableError as error:
            raise HTTPException(
                status_code=503,
                detail="Local source storage is unavailable.",
            ) from error
        except (UnicodeEncodeError, TypeError, ValueError) as error:
            raise HTTPException(
                status_code=400, detail="Invalid local source registration."
            ) from error
        return {
            "source": {
                "source_id": registration.source.artifact.source_id,
                "version": registration.source.artifact.version,
                "sha256": registration.source.artifact.sha256,
                "byte_size": registration.source.artifact.byte_size,
                "media_type": registration.source.artifact.media_type,
                "declared_source_class": registration.source.artifact.declared_source_class,
                "source_class": registration.source.artifact.declared_source_class,
                "source_class_verified": registration.source.artifact.source_class_verified,
                "acquired_at": registration.source.artifact.acquired_at,
                "parser_version": registration.source.artifact.parser_version,
                "chunk_count": len(registration.source.chunks),
                "predecessor_version": registration.predecessor_version,
                "status": registration.status,
            },
            "created": registration.created,
            "ingestion_event": {
                "event_id": registration.ingestion_event.event_id,
                "occurred_at": registration.ingestion_event.occurred_at,
                "outcome": registration.ingestion_event.outcome,
            },
            "retention": "persistent_local_file"
            if runtime.storage_mode == "persistent_local_file"
            else "process_memory",
            "evidence_status": "not_qualified",
            "ingestion_diagnostics": list(registration.source.diagnostics),
        }

    @application.post("/api/v1/sources/registered/search")
    def search_registered_source(
        request: RegisteredSourceSearchRequest, http_request: Request
    ) -> dict[str, Any]:
        """Retrieve from an explicitly registered immutable source version."""
        authorize_action(
            http_request,
            "read",
            "source_registry",
            f"{request.source_id}:{request.version}",
            "source_registry",
        )
        registration = application.state.source_registry.registration(
            request.source_id, request.version
        )
        if registration is None:
            raise HTTPException(
                status_code=404, detail="Registered source version not found."
            )
        ingestion_status = registration.ingestion_status
        if ingestion_status not in {None, "complete", "partial"}:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "source_ingestion_incomplete",
                    "message": (
                        "Registered source ingestion is incomplete; retry after "
                        "ingestion reaches a complete or partial state."
                    ),
                    "next_action": "Retry this source search after ingestion completes.",
                },
            )
        latest = application.state.source_registry.latest(request.source_id)
        source = application.state.source_registry.get(
            request.source_id, request.version
        )
        if source is None:
            raise HTTPException(
                status_code=404, detail="Registered source version not found."
            )
        source_status = registration.status
        retrieval_warnings = []
        if source_status == "withdrawn":
            retrieval_warnings.append(
                "Withdrawn source version is retained for historical review; "
                "verify current applicability before use."
            )
        if ingestion_status == "partial":
            retrieval_warnings.append(
                "Source ingestion is partial; retrieved chunks may not cover every page."
            )
        retrieval_warning = " ".join(retrieval_warnings) or None
        try:
            result = retrieve_local_chunks(
                source.chunks, request.query, limit=request.limit
            )
        except (TypeError, ValueError) as error:
            raise HTTPException(
                status_code=400, detail="Invalid local source search request."
            ) from error
        return {
            "source": {
                "source_id": source.artifact.source_id,
                "version": source.artifact.version,
                "sha256": source.artifact.sha256,
                "byte_size": source.artifact.byte_size,
                "declared_source_class": source.artifact.declared_source_class,
                "source_class": source.artifact.declared_source_class,
                "source_class_verified": source.artifact.source_class_verified,
                "parser_version": source.artifact.parser_version,
                "chunk_count": len(source.chunks),
                "status": source_status,
                "ingestion_status": ingestion_status,
                "retrieval_warning": retrieval_warning,
                "historical_retrieval": request.version
                != (latest.artifact.version if latest is not None else None),
                "ingestion_diagnostics": list(source.diagnostics),
            },
            "retrieval": {
                "method_version": result.method_version,
                "query": result.query,
                "retrieved_at": datetime.now(UTC)
                .isoformat(timespec="microseconds")
                .replace("+00:00", "Z"),
                "hits": [
                    {
                        "chunk_id": hit.chunk_id,
                        "source_id": hit.source_id,
                        "source_version": hit.source_version,
                        "source_sha256": hit.source_sha256,
                        "parser_version": hit.parser_version,
                        "locator": hit.locator,
                        "byte_start": hit.byte_start,
                        "byte_end": hit.byte_end,
                        "text": hit.text,
                        "content_trust": "untrusted_source_data",
                        "instruction_authority": "none",
                        "matched_terms": list(hit.matched_terms),
                        "score": hit.score,
                    }
                    for hit in result.hits
                ],
                "limitation": result.limitation,
            },
            "retention": "persistent_local_file"
            if runtime.storage_mode == "persistent_local_file"
            else "process_memory",
            "evidence_status": "not_qualified",
        }

    @application.get("/api/v1/sources/{source_id}/versions")
    def list_local_source_versions(
        source_id: str, http_request: Request
    ) -> dict[str, Any]:
        """List retained source-version metadata without exposing raw source bytes."""
        authorize_action(
            http_request, "read", "source_registry", source_id, "source_registry"
        )
        versions = application.state.source_registry.list_versions(source_id)
        return {
            "source_id": source_id,
            "versions": [
                {
                    "version": registration.source.artifact.version,
                    "sha256": registration.source.artifact.sha256,
                    "byte_size": registration.source.artifact.byte_size,
                    "media_type": registration.source.artifact.media_type,
                    "declared_source_class": registration.source.artifact.declared_source_class,
                    "source_class": registration.source.artifact.declared_source_class,
                    "source_class_verified": registration.source.artifact.source_class_verified,
                    "acquired_at": registration.source.artifact.acquired_at,
                    "parser_version": registration.source.artifact.parser_version,
                    "chunk_count": len(registration.source.chunks),
                    "predecessor_version": registration.predecessor_version,
                    "status": registration.status,
                    "ingestion_diagnostics": list(registration.source.diagnostics),
                }
                for registration in versions
            ],
            "retention": "persistent_local_file"
            if runtime.storage_mode == "persistent_local_file"
            else "process_memory",
            "evidence_status": "not_qualified",
        }

    @application.post("/api/v1/sources/{source_id}/versions/{version}/withdraw")
    def withdraw_local_source_version(
        source_id: str,
        version: str,
        request: SourceWithdrawalRequest,
        http_request: Request,
    ) -> dict[str, Any]:
        """Mark a source version withdrawn while retaining its immutable history."""
        authorize_action(
            http_request,
            "protected_change",
            "source_registry",
            f"{source_id}:{version}",
            "source_registry",
        )
        try:
            registration = application.state.source_registry.withdraw(
                source_id, version, reason=request.reason
            )
        except KeyError as error:
            raise HTTPException(
                status_code=404, detail="Registered source version not found."
            ) from error
        except StorageUnavailableError as error:
            raise HTTPException(
                status_code=503, detail="Local source storage is unavailable."
            ) from error
        return {
            "source_id": source_id,
            "version": version,
            "sha256": registration.source.artifact.sha256,
            "status": registration.status,
            "evidence_status": "not_qualified",
            "retention": "persistent_local_file"
            if runtime.storage_mode == "persistent_local_file"
            else "process_memory",
        }

    @application.get("/api/v1/sources/{source_id}/ingestion-events")
    def list_local_source_ingestion_events(
        source_id: str, http_request: Request
    ) -> dict[str, Any]:
        """Expose append-only registration attempts, including idempotent repeats."""
        authorize_action(
            http_request, "read", "source_registry", source_id, "source_registry"
        )
        events = application.state.source_registry.list_ingestion_events(source_id)
        return {
            "source_id": source_id,
            "events": [
                {
                    "event_id": event.event_id,
                    "occurred_at": event.occurred_at,
                    "source_version": event.source_version,
                    "source_sha256": event.source_sha256,
                    "outcome": event.outcome,
                }
                for event in events
            ],
            "retention": "persistent_local_file"
            if runtime.storage_mode == "persistent_local_file"
            else "process_memory",
        }

    return application


def _error_payload(
    code: str,
    message: str,
    request_id: str,
    *,
    retryable: bool,
    next_action: str = "Review the request and try again when appropriate.",
) -> dict[str, Any]:
    if next_action == "Review the request and try again when appropriate.":
        next_action = {
            "payload_too_large": "Reduce the request body to at most 1 MiB.",
            "dependency_unavailable": "Check the configured local dependency and retry when it is available.",
            "internal_error": "Keep the request ID and inspect the local service logs before retrying.",
        }.get(code, next_action)
    return {
        "error": {
            "code": code,
            "message": message,
            "request_id": request_id,
            "retryable": retryable,
            "next_action": next_action,
        }
    }


def _request_id_from_scope(scope: dict[str, Any]) -> str:
    for name, value in scope.get("headers", []):
        if name.lower() == b"x-request-id":
            candidate = cast(str, value.decode("ascii", errors="ignore"))
            if _SAFE_REQUEST_ID.fullmatch(candidate):
                return candidate
    return uuid.uuid4().hex


def _content_length_from_scope(scope: dict[str, Any]) -> int | None:
    values = [
        value
        for name, value in scope.get("headers", [])
        if name.lower() == b"content-length"
    ]
    if len(values) > 1:
        return _MAX_REQUEST_BYTES + 1
    if not values:
        return None
    try:
        text_value = values[0].decode("ascii")
        if not text_value.isdecimal():
            return _MAX_REQUEST_BYTES + 1
        return int(text_value)
    except (UnicodeDecodeError, ValueError):
        return _MAX_REQUEST_BYTES + 1


async def _send_payload_too_large(send: ASGISend, request_id: str) -> None:
    payload = json.dumps(
        _error_payload(
            "payload_too_large",
            "Request body exceeds the 1 MiB limit.",
            request_id,
            retryable=False,
        )
    ).encode()
    await send(
        {
            "type": "http.response.start",
            "status": 413,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(payload)).encode()),
                (b"x-request-id", request_id.encode()),
            ],
        }
    )
    await send({"type": "http.response.body", "body": payload})


def __getattr__(name: str) -> Any:
    if name == "app":
        return create_app()
    raise AttributeError(name)
