"""Explicit local source ingestion contracts; no external retrieval is enabled."""

from .document_source import ingest_docx_bytes, ingest_html_bytes
from .local_file_acquisition import acquire_local_file, acquire_local_pdf
from .local_retrieval import (
    LexicalRetrievalAdapter,
    LocalRetrievalAdapter,
    RetrievalHit,
    RetrievalResult,
    retrieve_local_chunks,
)
from .local_source import (
    IngestedSource,
    PatientSourceProcessingDisabledError,
    SourceArtifact,
    SourceChunk,
    ingest_local_pdf,
    ingest_local_text,
)
from .source_registry import (
    LocalSourceRegistry,
    SourceIngestionEvent,
    SourceRegistration,
    SourceVersionConflictError,
)

__all__ = [
    "IngestedSource",
    "LocalSourceRegistry",
    "PatientSourceProcessingDisabledError",
    "LocalRetrievalAdapter",
    "LexicalRetrievalAdapter",
    "RetrievalHit",
    "RetrievalResult",
    "SourceArtifact",
    "SourceChunk",
    "SourceIngestionEvent",
    "SourceRegistration",
    "SourceVersionConflictError",
    "ingest_local_text",
    "ingest_local_pdf",
    "ingest_docx_bytes",
    "ingest_html_bytes",
    "acquire_local_file",
    "acquire_local_pdf",
    "retrieve_local_chunks",
]
"""Adapters for explicit, bounded external and local source inputs."""
