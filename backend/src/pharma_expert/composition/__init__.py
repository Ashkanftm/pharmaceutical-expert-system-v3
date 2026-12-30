"""Application construction and runtime configuration."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from pharma_expert.application import AssessmentRepository, InMemoryAssessmentRepository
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
    "compose_canonical_scientific_records",
    "configure_runtime",
    "load_settings",
]
