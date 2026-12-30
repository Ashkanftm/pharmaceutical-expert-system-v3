"""Application construction and runtime configuration."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from pharma_expert.application import (
    AssessmentRepository,
    InMemoryAssessmentRepository,
    Professor,
)
from pharma_expert.application.professor_capabilities import review_record_capability
from pharma_expert.domain.capabilities import (
    CapabilityDefinition,
    CapabilityRegistry,
    CapabilityState,
)
from pharma_expert.infrastructure.config import ConfigurationError, Settings
from pharma_expert.infrastructure.logging import configure_logging
from pharma_expert.infrastructure.postgres_repository import (
    PostgreSQLScientificRecordRepository,
)
from pharma_expert.infrastructure.sqlite_repository import SQLiteAssessmentRepository


@dataclass(frozen=True, slots=True)
class LocalAssessmentRuntime:
    """Dependencies and advertised storage mode for the local HTTP adapter."""

    repository_factory: Callable[[], AssessmentRepository]
    storage_mode: str



def compose_professor() -> Professor:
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
    return Professor(
        registry,
        {"scientific_record_completeness_review": review_record_capability},
    )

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
