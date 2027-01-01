"""Application construction and runtime configuration."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from pharma_expert.application import (
    AssessmentRepository,
    InMemoryAssessmentRepository,
    Professor,
)
from pharma_expert.application.evidence_qualification import qualify_evidence_candidate
from pharma_expert.application.professor_capabilities import (
    qualify_evidence_capability,
    review_claim_evidence_integrity_capability,
    review_claim_evidence_readiness_capability,
    review_record_capability,
)
from pharma_expert.domain.capabilities import (
    CapabilityDefinition,
    CapabilityRegistry,
    CapabilityState,
)
from pharma_expert.domain.models import Claim, Evidence
from pharma_expert.infrastructure.config import ConfigurationError, Settings
from pharma_expert.infrastructure.logging import configure_logging
from pharma_expert.infrastructure.postgres_repository import (
    PostgreSQLScientificRecordRepository,
)
from pharma_expert.infrastructure.sqlite_repository import SQLiteAssessmentRepository
from pharma_expert.integrations import (
    LocalSourceRegistry,
    retrieve_local_chunks,
)


@dataclass(frozen=True, slots=True)
class LocalAssessmentRuntime:
    """Dependencies and advertised storage mode for the local HTTP adapter."""

    repository_factory: Callable[[], AssessmentRepository]
    storage_mode: str


def compose_professor(source_registry: LocalSourceRegistry | None = None) -> Professor:
    """Compose the currently executable Professor capability set."""
    registry = CapabilityRegistry(
        (
            CapabilityDefinition(
                capability_id="scientific_record_completeness_review",
                version="1.0.0",
                title="Scientific record completeness review",
                description=(
                    "Check required fields and explicit missing values in a "
                    "structured scientific record."
                ),
                state=CapabilityState.AVAILABLE,
                operations=("review",),
                catalog_refs=("L01-S06-C01", "L02-S03-C03"),
                limitations=(
                    "Structural completeness does not establish scientific validity.",
                    "This capability does not generate clinical recommendations.",
                ),
            ),
            CapabilityDefinition(
                capability_id="evidence_claim_integrity_review",
                version="1.0.0",
                title="Evidence and claim integrity review",
                description=(
                    "Validate structural links between a claim, typed evidence "
                    "records and explicitly recorded conflicts."
                ),
                state=CapabilityState.AVAILABLE,
                operations=("review",),
                catalog_refs=("L02-S03-C01", "L02-S03-C02", "L02-S04-C01"),
                limitations=(
                    "Structural integrity does not assess evidence quality or truth.",
                    "Conflict links are checked but conflicts are not resolved.",
                ),
            ),
            CapabilityDefinition(
                capability_id="claim_evidence_readiness_review",
                version="1.0.0",
                title="Claim and evidence readiness review",
                description=(
                    "Combine structural claim integrity with exact source-bound "
                    "evidence qualification before manual scientific assessment."
                ),
                state=CapabilityState.PARTIAL,
                operations=("review",),
                catalog_refs=("L02-S03-C01", "L02-S03-C02", "L02-S04-C01"),
                limitations=(
                    "Readiness is not a scientific assessment or truth determination.",
                    "Unqualified or structurally invalid evidence blocks assessment readiness.",
                    "Semantic relevance and methodological validity remain unresolved.",
                ),
            ),
            CapabilityDefinition(
                capability_id="evidence_qualification_screening",
                version="1.0.0",
                title="Evidence qualification screening",
                description=(
                    "Screen source provenance completeness and declared digest consistency, "
                    "while explicitly retaining semantic and methodological unknowns."
                ),
                state=CapabilityState.PARTIAL,
                operations=("qualify",),
                catalog_refs=("L02-S03-C01", "L02-S03-C02", "L02-S04-C01"),
                limitations=(
                    "Exact source binding requires a registered source ID, version, digest and matching locator.",
                    "Proposition relevance and methodological validity are not evaluated.",
                    "A matching caller-supplied digest is not independent source authentication.",
                    "A needs_review result is not positive scientific qualification.",
                    "This capability does not establish scientific truth or clinical suitability.",
                ),
            ),
            CapabilityDefinition(
                capability_id="local_source_candidate_retrieval",
                version="1.0.0",
                title="Local source candidate retrieval",
                description=(
                    "Retrieve relevant chunks from explicitly registered current "
                    "local scientific sources."
                ),
                state=CapabilityState.PARTIAL,
                operations=("search",),
                catalog_refs=("L02-S03-C02",),
                limitations=(
                    "Lexical relevance is not evidence qualification or scientific validation.",
                    "Only registered current local source versions are searched.",
                ),
            ),
            CapabilityDefinition(
                capability_id="patient_record_processing",
                version="1.0.0",
                title="Patient record processing",
                description=(
                    "Patient-specific ingestion and analysis; unavailable until "
                    "technical safeguards are implemented and verified."
                ),
                state=CapabilityState.GATED,
                operations=("ingest", "analyze"),
                requires_professional_review=True,
                accepts_patient_data=False,
                limitations=(
                    "Identity, authorization, privacy, patient-data isolation, "
                    "audit, retention, and recovery safeguards are not verified.",
                ),
            ),
            CapabilityDefinition(
                capability_id="clinical_recommendation_generation",
                version="1.0.0",
                title="Clinical recommendation generation",
                description=(
                    "Patient-specific advisory clinical output; unavailable "
                    "until the full clinical safety workflow is implemented."
                ),
                state=CapabilityState.GATED,
                operations=("generate",),
                requires_professional_review=True,
                clinical_output=True,
                limitations=(
                    "No validated clinical reasoning engine or professional "
                    "review workflow is implemented.",
                ),
            ),
        )
    )
    handlers = {
        "scientific_record_completeness_review": review_record_capability,
        "evidence_claim_integrity_review": review_claim_evidence_integrity_capability,
        "claim_evidence_readiness_review": review_claim_evidence_readiness_capability,
        "evidence_qualification_screening": qualify_evidence_capability,
    }
    if source_registry is not None:
        registered_sources = source_registry

        def search_registered_sources(payload: Mapping[str, object]) -> object:
            source_id = payload.get("source_id")
            query = payload.get("query")
            limit = payload.get("limit", 10)
            if not isinstance(source_id, str) or not source_id.strip():
                raise ValueError("source_id must be nonblank text")
            if not isinstance(query, str) or not query.strip():
                raise ValueError("query must be nonblank text")
            if not isinstance(limit, int) or isinstance(limit, bool):
                raise ValueError("limit must be an integer")
            registrations = registered_sources.list_versions(source_id)
            chunks = tuple(
                chunk
                for registration in registrations
                if registration.status == "current"
                for chunk in registration.source.chunks
            )
            result = retrieve_local_chunks(chunks, query, limit=limit)
            return {
                "method_version": result.method_version,
                "query": result.query,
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
            }

        handlers["local_source_candidate_retrieval"] = search_registered_sources

        def qualify_registered_evidence(payload: Mapping[str, object]) -> object:
            source_id = payload.get("source_id")
            evidence = payload.get("evidence")
            if not isinstance(source_id, str) or not source_id.strip():
                return qualify_evidence_capability(payload)
            if not isinstance(evidence, Evidence):
                raise TypeError("evidence must be an Evidence record")
            version = evidence.provenance.source_version
            registration = (
                registered_sources.registration(source_id, version)
                if version is not None
                else None
            )
            trusted_payload = dict(payload)
            trusted_payload["trusted_source_id"] = source_id
            if registration is None:
                trusted_payload["trusted_source_status"] = "not_found"
            else:
                trusted_payload["trusted_source_digest"] = (
                    registration.source.artifact.sha256
                )
                trusted_payload["trusted_source_status"] = registration.status
                trusted_payload["trusted_source_locators"] = tuple(
                    chunk.locator for chunk in registration.source.chunks
                )
            return qualify_evidence_capability(trusted_payload)

        handlers["evidence_qualification_screening"] = qualify_registered_evidence

        def review_registered_claim_readiness(
            payload: Mapping[str, object],
        ) -> object:
            claim = payload.get("claim")
            evidence_records = payload.get("evidence_records")
            source_ids = payload.get("source_ids", {})
            if not isinstance(claim, Claim):
                raise TypeError("claim must be a Claim")
            if not isinstance(evidence_records, tuple) or any(
                not isinstance(item, Evidence) for item in evidence_records
            ):
                raise TypeError("evidence_records must be a tuple of Evidence")
            if not isinstance(source_ids, dict) or any(
                not isinstance(key, str)
                or not isinstance(value, str)
                or not value.strip()
                for key, value in source_ids.items()
            ):
                raise TypeError("source_ids must map evidence IDs to source IDs")
            evidence_ids = {item.id for item in evidence_records}
            if not set(source_ids).issubset(evidence_ids):
                raise ValueError("source_ids contains an unknown evidence ID")
            qualification_reports = []
            for evidence in evidence_records:
                if evidence.id not in claim.evidence_ids:
                    continue
                source_id = source_ids.get(evidence.id)
                trusted_source_digest: str | None = None
                trusted_source_status: str | None = None
                trusted_source_locators: tuple[str, ...] | None = None
                if source_id is not None:
                    version = evidence.provenance.source_version
                    registration = (
                        registered_sources.registration(source_id, version)
                        if version is not None
                        else None
                    )
                    if registration is None:
                        trusted_source_status = "not_found"
                    else:
                        trusted_source_digest = registration.source.artifact.sha256
                        trusted_source_status = registration.status
                        trusted_source_locators = tuple(
                            chunk.locator for chunk in registration.source.chunks
                        )
                qualification_reports.append(
                    qualify_evidence_candidate(
                        evidence,
                        claim.statement,
                        trusted_source_id=source_id,
                        trusted_source_digest=trusted_source_digest,
                        trusted_source_status=trusted_source_status,
                        trusted_source_locators=trusted_source_locators,
                    )
                )
            readiness_payload = dict(payload)
            readiness_payload["qualification_reports"] = tuple(qualification_reports)
            return review_claim_evidence_readiness_capability(readiness_payload)

        handlers["claim_evidence_readiness_review"] = review_registered_claim_readiness
    return Professor(registry, handlers)


def load_settings(environ: Mapping[str, str] | None = None) -> Settings:
    """Load validated runtime settings from the process environment."""
    return Settings.from_env(dict(environ) if environ is not None else None)


def configure_runtime(settings: Settings) -> None:
    """Apply process-wide runtime configuration owned by composition."""
    configure_logging(settings.log_level)


def compose_local_assessment(database_path: str | None) -> LocalAssessmentRuntime:
    """Select the configured repository adapter for local assessment requests."""
    if database_path:
        repository = SQLiteAssessmentRepository(database_path)
        return LocalAssessmentRuntime(
            repository_factory=lambda: repository,
            storage_mode="persistent_local_file",
        )
    return LocalAssessmentRuntime(
        repository_factory=InMemoryAssessmentRepository,
        storage_mode="temporary_request_only",
    )


def compose_canonical_scientific_records(
    dsn: str | None = None,
) -> PostgreSQLScientificRecordRepository:
    """Construct the canonical adapter only from an explicit DSN."""
    if not dsn:
        raise ConfigurationError(
            "PHARMA_POSTGRES_DSN is required for canonical PostgreSQL storage"
        )
    return PostgreSQLScientificRecordRepository(dsn)


__all__ = [
    "LocalAssessmentRuntime",
    "AssessmentRepository",
    "ConfigurationError",
    "compose_local_assessment",
    "compose_professor",
    "compose_canonical_scientific_records",
    "configure_runtime",
    "load_settings",
]
