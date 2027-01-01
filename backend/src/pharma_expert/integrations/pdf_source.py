"""Bounded PDF text extraction retaining original artifact provenance."""

from __future__ import annotations

import hashlib
import io
import re
import threading
import time
import warnings
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

import pypdf
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from .local_source import (
    IngestedSource,
    PatientSourceProcessingDisabledError,
    SourceArtifact,
    SourceChunk,
)
from .pdf_ocr import PdfOcrError, PdfPageOcrAdapter

MAX_PDF_BYTES = 128 * 1024 * 1024
MAX_PDF_PAGES = 7000
PARSER_VERSION = "pypdf-" + pypdf.__version__ + "-layout-v3"
_MAX_CHUNKS = 100_000
_LEASE_RENEW_INTERVAL_SECONDS = 40
_SOURCE_ID = re.compile(r"^[a-z][a-z0-9_]*:[A-Za-z0-9][A-Za-z0-9._~-]{0,127}$")


def pdf_parser_version(ocr_adapter: PdfPageOcrAdapter | None = None) -> str:
    """Return a reproducible parser identity for the selected PDF extraction path."""
    if ocr_adapter is None:
        return PARSER_VERSION
    identity = ocr_adapter.parser_identity
    if not isinstance(identity, str) or not re.fullmatch(
        r"[A-Za-z0-9._+-]{1,230}", identity
    ):
        raise PdfOcrError("OCR adapter parser identity is invalid")
    return f"{PARSER_VERSION}+{identity}"


def is_supported_pdf_parser_version(value: str) -> bool:
    """Recognize the current text parser and its versioned optional OCR variants."""
    return value == PARSER_VERSION or (
        isinstance(value, str)
        and value.startswith(PARSER_VERSION + "+ocr-")
        and len(value) <= 256
        and re.fullmatch(r"[A-Za-z0-9._+-]+", value) is not None
    )


_INSTRUCTION_MARKERS = re.compile(
    r"(?im)^\s*(?:ignore (?:all )?(?:previous|system|developer) instructions|system prompt:|developer message:|change (?:the )?(?:system )?configuration|grant (?:admin|root) access)\b"
)


class PdfIngestionError(ValueError):
    """PDF input is malformed, unsupported, or exceeds a parser bound."""


@dataclass(frozen=True, slots=True)
class PdfPage:
    number: int
    locator: str
    char_start: int
    char_end: int
    status: str


@dataclass(frozen=True, slots=True)
class IngestedPdf:
    source: IngestedSource
    pages: tuple[PdfPage, ...]
    status: str
    metadata: tuple[tuple[str, str], ...]


def _normalized_line_spans(
    text: str, *, base_offset: int = 0
) -> tuple[tuple[int, int, int, str], ...]:
    """Return line spans using UTF-8 byte offsets in normalized text."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    spans: list[tuple[int, int, int, str]] = []
    offset = base_offset
    lines = normalized.splitlines(keepends=True)
    for line_number, line in enumerate(lines, 1):
        line_bytes = len(line.encode("utf-8"))
        spans.append((line_number, offset, offset + line_bytes, line.strip()))
        offset += line_bytes
    return tuple(spans)


def _normalized_pdf_text(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n").strip("\n")


def iter_pdf_pages(
    *,
    source_id: str,
    version: str,
    acquired_at: str,
    content: bytes,
    start_page: int = 1,
    end_page: int | None = None,
    declared_source_class: str = "scientific",
    max_bytes: int = MAX_PDF_BYTES,
    max_pages: int = MAX_PDF_PAGES,
    password: str | None = None,
    ocr_adapter: PdfPageOcrAdapter | None = None,
) -> Iterator[tuple[int, str, str, tuple[SourceChunk, ...]]]:
    """Yield extracted page batches without retaining the complete text corpus.

    The source bytes remain caller-owned and immutable. Each result contains
    bounded page outcomes and chunks for that page range. Chunk offsets are
    page-local UTF-8 byte offsets, so they remain stable during resume.
    """
    if not isinstance(declared_source_class, str):
        raise ValueError("declared_source_class is unsupported")
    if declared_source_class == "patient":
        raise PatientSourceProcessingDisabledError(
            "patient source processing is disabled pending verified technical controls"
        )
    if declared_source_class not in {"scientific", "synthetic_test"}:
        raise ValueError("declared_source_class is unsupported")
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes < 1:
        raise ValueError("max_bytes must be positive")
    if not isinstance(max_pages, int) or isinstance(max_pages, bool) or max_pages < 1:
        raise ValueError("max_pages must be positive")
    if not isinstance(content, bytes) or len(content) > max_bytes:
        raise PdfIngestionError("PDF is empty or exceeds configured byte limit")
    try:
        reader = PdfReader(io.BytesIO(content), strict=True)
        if reader.is_encrypted:
            if not password or reader.decrypt(password) == 0:
                raise PdfIngestionError(
                    "encrypted PDF requires a valid explicit password"
                )
        count = len(reader.pages)
    except PdfIngestionError:
        raise
    except (PdfReadError, ValueError, OSError) as error:
        raise PdfIngestionError("malformed PDF structure") from error
    stop = count if end_page is None else end_page
    if count < 1 or count > max_pages or not 1 <= start_page <= stop <= count:
        raise PdfIngestionError("PDF page range is outside configured bounds")
    # Page-at-a-time extraction is intentionally sequential: pypdf reader and
    # its object cache are shared, and concurrent access is not assumed safe.
    digest = hashlib.sha256(content).hexdigest()
    parser_version = pdf_parser_version(ocr_adapter)
    # pypdf caches resolved page objects; clear that cache at each page boundary
    # so long documents retain memory proportional to active page content.
    extraction_seconds = 0.0
    for index in range(start_page - 1, stop):
        number = index + 1
        try:
            page = reader.pages[index]
            extraction_started = time.perf_counter()
            text = page.extract_text(extraction_mode="layout") or ""
            extraction_seconds += time.perf_counter() - extraction_started
            state = "extracted" if text.strip() else "empty"
        except (PdfReadError, ValueError, TypeError, KeyError, IndexError):
            text, state = "", "failed"
        text = _normalized_pdf_text(text)
        if state in {"empty", "failed"} and ocr_adapter is not None:
            try:
                text = _normalized_pdf_text(ocr_adapter.extract_page(content, number))
                state = "extracted" if text.strip() else "empty"
            except PdfOcrError:
                state = "failed"
        chunks: list[SourceChunk] = []
        if state == "extracted":
            spans = _normalized_line_spans(text)
            for line_number, start, end, line_text in spans:
                if not line_text:
                    continue
                locator = (
                    f"page:{number}"
                    if len(spans) == 1
                    else f"page:{number}/line:{line_number}"
                )
                key = f"{digest}:{parser_version}:{locator}".encode()
                chunks.append(
                    SourceChunk(
                        "chunk:" + hashlib.sha256(key).hexdigest(),
                        source_id,
                        version,
                        digest,
                        parser_version,
                        number * 100_000 + line_number,
                        locator,
                        start,
                        end,
                        line_text,
                    )
                )
        yield number, text, state, tuple(chunks)
        reader.resolved_objects.clear()
        reader._known_objects.clear()


def _extract_pdf_range(
    *,
    source_id: str,
    version: str,
    content: bytes,
    start_page: int,
    end_page: int,
    password: str | None = None,
    ocr_adapter: PdfPageOcrAdapter | None = None,
) -> tuple[tuple[int, str, str, tuple[SourceChunk, ...]], ...]:
    """Extract one page batch through one bounded reader."""
    # pypdf retains resolved indirect objects on the reader. Reopen from the
    # original immutable bytes at each bounded batch so those caches cannot
    # grow across the full corpus.
    return tuple(
        iter_pdf_pages(
            source_id=source_id,
            version=version,
            acquired_at="1970-01-01T00:00:00Z",
            content=content,
            start_page=start_page,
            end_page=end_page,
            password=password,
            ocr_adapter=ocr_adapter,
        )
    )


class _PageLeaseHeartbeat:
    """Renew a claimed batch while synchronous PDF extraction is running."""

    def __init__(
        self,
        repository: Any,
        source_id: str,
        version: str,
        parser_version: str,
        lease_tokens: dict[int, str],
        *,
        interval_seconds: float = _LEASE_RENEW_INTERVAL_SECONDS,
    ) -> None:
        self._repository = repository
        self._source_id = source_id
        self._version = version
        self._parser_version = parser_version
        self._lease_tokens = lease_tokens
        self._interval_seconds = interval_seconds
        self._stop = threading.Event()
        self._error: BaseException | None = None
        self._thread = threading.Thread(target=self._run, daemon=True)

    def __enter__(self) -> _PageLeaseHeartbeat:
        self._thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self._stop.set()
        self._thread.join()

    def check(self) -> None:
        if self._error is not None:
            raise PdfIngestionError("PDF page lease renewal failed") from self._error

    def _run(self) -> None:
        while not self._stop.wait(self._interval_seconds):
            try:
                self._repository.renew_source_page_leases(
                    self._source_id,
                    self._version,
                    self._parser_version,
                    self._lease_tokens,
                )
            except Exception as error:
                self._error = error
                self._stop.set()


def ingest_pdf_incrementally(
    *,
    repository: Any,
    source_id: str,
    version: str,
    acquired_at: str,
    content: bytes,
    batch_size: int = 50,
    interruption_hook: Callable[[int], None] | None = None,
) -> dict[str, object]:
    """Compatibility entry point for the resumable PDF pipeline."""
    return ingest_pdf_resumable(
        repository=repository,
        source_id=source_id,
        version=version,
        acquired_at=acquired_at,
        content=content,
        batch_size=batch_size,
        on_batch=(lambda _processed, batch: interruption_hook(batch))
        if interruption_hook
        else None,
    )


def _legacy_ingest_pdf_incrementally(
    *,
    repository: Any,
    source_id: str,
    version: str,
    acquired_at: str,
    content: bytes,
    batch_size: int = 50,
    interruption_hook: Callable[[int], None] | None = None,
) -> dict[str, object]:
    """Prior prototype retained while compatibility is reviewed."""
    from .local_source import IngestedSource, SourceArtifact

    if not 1 <= batch_size <= 500:
        raise ValueError("batch_size must be from 1 to 500")
    digest = hashlib.sha256(content).hexdigest()
    timestamp = datetime.fromisoformat(acquired_at.replace("Z", "+00:00"))
    normalized = (
        timestamp.astimezone(UTC)
        .isoformat(timespec="microseconds")
        .replace("+00:00", "Z")
    )
    reader = PdfReader(io.BytesIO(content), strict=True)
    if reader.is_encrypted:
        raise PdfIngestionError("encrypted PDF requires explicit password support")
    page_count = len(reader.pages)
    if page_count < 1 or page_count > MAX_PDF_PAGES:
        raise PdfIngestionError("PDF page count is outside configured bounds")
    artifact = SourceArtifact(
        source_id,
        version,
        "application/pdf",
        normalized,
        "scientific",
        PARSER_VERSION,
        content,
        digest,
        len(content),
    )
    source = IngestedSource(
        artifact,
        (),
        (),
    )
    from .source_registry import LocalSourceRegistry

    registration = LocalSourceRegistry(repository).register(source)
    repository.begin_page_ingestion(
        source_id, version, digest, PARSER_VERSION, page_count
    )
    repository.set_source_ingestion_status(source_id, version, "in_progress")
    started = time.perf_counter()
    batches = 0
    while leases := repository.claim_source_pages(
        source_id, version, PARSER_VERSION, limit=batch_size
    ):
        lease_tokens = dict(leases)
        batch_numbers = tuple(lease_tokens)
        extracted = {
            row[0]: row
            for row in _extract_pdf_range(
                source_id=source_id,
                version=version,
                content=content,
                start_page=min(batch_numbers),
                end_page=max(batch_numbers),
            )
        }
        pages = []
        for number in batch_numbers:
            _, text, status, chunks = extracted[number]
            diagnostics = (
                ("Page has no extractable text; OCR was not run.",)
                if status == "empty"
                else (("Page extraction failed.",) if status == "failed" else ())
            )
            pages.append((number, status, diagnostics, chunks))
        repository.persist_source_page_batch(
            source_id,
            version,
            digest,
            PARSER_VERSION,
            tuple(pages),
            lease_tokens=lease_tokens,
        )
        batches += 1
        if interruption_hook is not None:
            interruption_hook(batches)
    counts = repository.source_page_counts(source_id, version)
    failed = counts.get("failed", 0)
    empty = counts.get("empty", 0)
    status = (
        "failed"
        if failed
        else "partial"
        if empty or counts.get("partial", 0)
        else "complete"
    )
    if counts.get("pending", 0):
        status = "interrupted"
    repository.set_source_ingestion_status(source_id, version, status)
    return {
        "status": status,
        "pages": counts,
        "chunks": len(repository.source_page_chunks(source_id, version)),
        "batches": batches,
        "duration_seconds": time.perf_counter() - started,
        "created": registration.created,
    }


def ingest_pdf_resumable(
    *,
    repository: Any,
    source_id: str,
    version: str,
    acquired_at: str,
    content: bytes,
    batch_size: int = 25,
    declared_source_class: str = "scientific",
    password: str | None = None,
    on_batch: Callable[[int, int], None] | None = None,
    ocr_adapter: PdfPageOcrAdapter | None = None,
) -> dict[str, object]:
    """Extract and checkpoint PDF pages through the SQLite repository."""
    # Validate the complete request before the first repository mutation.
    # In particular, bool is an int subclass and must not be accepted as a
    # page-batch size.
    if (
        not isinstance(batch_size, int)
        or isinstance(batch_size, bool)
        or not 1 <= batch_size <= 500
    ):
        raise ValueError("batch_size must be an integer from 1 to 500")
    if not isinstance(declared_source_class, str) or declared_source_class not in {
        "scientific",
        "synthetic_test",
    }:
        if declared_source_class == "patient":
            raise PatientSourceProcessingDisabledError(
                "patient source processing is disabled pending verified technical controls"
            )
        raise ValueError("declared_source_class is unsupported")
    if not isinstance(source_id, str) or not _SOURCE_ID.fullmatch(source_id):
        raise ValueError("source_id must be a namespaced stable identifier")
    if (
        not isinstance(version, str)
        or not version.strip()
        or version != version.strip()
    ):
        raise ValueError(
            "source version must be nonblank without surrounding whitespace"
        )
    if (
        not isinstance(content, bytes)
        or not content
        or not content.startswith(b"%PDF-")
        or len(content) > MAX_PDF_BYTES
    ):
        raise PdfIngestionError("PDF is invalid or exceeds configured byte limit")
    if not isinstance(acquired_at, str):
        raise ValueError("acquired_at must be a timezone-aware ISO-8601 timestamp")
    try:
        acquired = datetime.fromisoformat(acquired_at.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(
            "acquired_at must be a timezone-aware ISO-8601 timestamp"
        ) from error
    if acquired.tzinfo is None or acquired.utcoffset() is None:
        raise ValueError("acquired_at must be timezone-aware ISO-8601")
    digest = hashlib.sha256(content).hexdigest()
    parser_version = pdf_parser_version(ocr_adapter)
    normalized = (
        acquired.astimezone(UTC)
        .isoformat(timespec="microseconds")
        .replace("+00:00", "Z")
    )
    total = _pdf_page_count(content, password=password)
    if not 1 <= total <= MAX_PDF_PAGES:
        raise PdfIngestionError("PDF page count is outside configured bounds")
    artifact = SourceArtifact(
        source_id,
        version,
        "application/pdf",
        normalized,
        declared_source_class,
        parser_version,
        content,
        digest,
        len(content),
    )
    parsed_source = IngestedSource(
        artifact,
        (),
        (),
    )
    # Register source identity without reconstructing every version and all
    # persisted chunks into a process-local registry. The repository owns the
    # durable source-version uniqueness and digest conflict checks.
    from .source_registry import SourceIngestionEvent

    repository.register_pdf_source_identity(
        parsed_source,
        SourceIngestionEvent(
            str(uuid4()), normalized, source_id, version, digest, "created"
        ),
    )
    repository.begin_page_ingestion(source_id, version, digest, parser_version, total)
    processed = 0
    persisted_chunks = 0
    persistence_seconds = 0.0
    extraction_seconds = 0.0
    batches = 0
    while claimed_pages := repository.claim_source_pages(
        source_id, version, parser_version, limit=batch_size
    ):
        lease_tokens = dict(claimed_pages)
        batch_pending = tuple(lease_tokens)
        batch_started = time.perf_counter()
        extraction_started = time.perf_counter()
        with _PageLeaseHeartbeat(
            repository, source_id, version, parser_version, lease_tokens
        ) as heartbeat:
            extracted = {
                row[0]: row
                for row in _extract_pdf_range(
                    source_id=source_id,
                    version=version,
                    content=content,
                    start_page=min(batch_pending),
                    end_page=max(batch_pending),
                    password=password,
                    ocr_adapter=ocr_adapter,
                )
            }
            heartbeat.check()
        extraction_seconds += time.perf_counter() - extraction_started
        rows = []
        page_text_byte_lengths: dict[int, int] = {}
        for number in batch_pending:
            _, page_text, status, chunks = extracted[number]
            page_text_byte_lengths[number] = len(page_text.encode("utf-8"))
            diagnostics = (
                ("Page has no extractable text; OCR was not run.",)
                if status == "empty"
                else ("Page extraction failed.",)
                if status == "failed"
                else ()
            )
            rows.append((number, status, diagnostics, chunks))
            persisted_chunks += len(chunks)
        persistence_started = time.perf_counter()
        repository.persist_source_page_batch(
            source_id,
            version,
            digest,
            parser_version,
            tuple(rows),
            lease_tokens=lease_tokens,
            page_text_byte_lengths=page_text_byte_lengths,
        )
        persistence_seconds += time.perf_counter() - persistence_started
        processed += len(rows)
        batches += 1
        if batches % 25 == 0:
            print(
                f"PDF ingestion checkpoint: {processed}/{total} pages, "
                f"batch={batches}, batch_seconds={time.perf_counter() - batch_started:.2f}",
                flush=True,
            )
        if on_batch is not None:
            on_batch(processed, batches)
    counts = repository.source_page_counts(source_id, version)
    if sum(counts.values()) == total and not counts.get("pending", 0):
        status = (
            "failed"
            if counts.get("failed", 0)
            else "partial"
            if counts.get("empty", 0) or counts.get("partial", 0)
            else "complete"
        )
        repository.set_source_ingestion_status(source_id, version, status)
    return {
        "total_pages": total,
        "processed_pages": processed,
        "page_counts": counts,
        "chunks_persisted_this_run": persisted_chunks,
        "batches": batches,
        "extraction_seconds": extraction_seconds,
        "persistence_seconds": persistence_seconds,
        "total_seconds": extraction_seconds + persistence_seconds,
        "pages_per_second_this_run": (
            processed / (extraction_seconds + persistence_seconds)
            if extraction_seconds + persistence_seconds
            else 0.0
        ),
        "source_sha256": digest,
        "parser_version": parser_version,
    }


def _pdf_page_count(content: bytes, *, password: str | None = None) -> int:
    try:
        reader = PdfReader(io.BytesIO(content), strict=True)
        if reader.is_encrypted and (not password or reader.decrypt(password) == 0):
            raise PdfIngestionError("encrypted PDF requires a valid explicit password")
        return len(reader.pages)
    except PdfIngestionError:
        raise
    except (PdfReadError, ValueError, OSError, TypeError) as error:
        raise PdfIngestionError("malformed PDF structure") from error


def extract_pdf_page(
    *,
    source_id: str,
    version: str,
    content: bytes,
    number: int,
    password: str | None = None,
    ocr_adapter: PdfPageOcrAdapter | None = None,
) -> tuple[str, str, tuple[SourceChunk, ...]]:
    outcome = next(
        iter_pdf_pages(
            source_id=source_id,
            version=version,
            acquired_at="1970-01-01T00:00:00Z",
            content=content,
            start_page=number,
            end_page=number,
            password=password,
            ocr_adapter=ocr_adapter,
        )
    )
    _, text, status, chunks = outcome
    return text, status, chunks


def ingest_pdf_bytes(
    *,
    source_id: str,
    version: str,
    acquired_at: str,
    content: bytes,
    declared_source_class: str = "scientific",
    max_bytes: int = MAX_PDF_BYTES,
    max_pages: int = MAX_PDF_PAGES,
    password: str | None = None,
    ocr_adapter: PdfPageOcrAdapter | None = None,
) -> IngestedPdf:
    if declared_source_class == "patient":
        raise PatientSourceProcessingDisabledError(
            "patient source processing is disabled pending verified technical controls"
        )
    if declared_source_class not in {"scientific", "synthetic_test"}:
        raise ValueError("declared_source_class is unsupported")
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes < 1:
        raise ValueError("max_bytes must be positive")
    if (
        not isinstance(content, bytes)
        or not content
        or not content.startswith(b"%PDF-")
    ):
        raise PdfIngestionError("input is not a nonempty PDF byte stream")
    if len(content) > max_bytes:
        raise PdfIngestionError("PDF exceeds configured byte limit")
    if not isinstance(max_pages, int) or isinstance(max_pages, bool) or max_pages < 1:
        raise ValueError("max_pages must be positive")
    digest = hashlib.sha256(content).hexdigest()
    parser_version = pdf_parser_version(ocr_adapter)
    try:
        reader = PdfReader(io.BytesIO(content), strict=True)
        if reader.is_encrypted:
            if not password or reader.decrypt(password) == 0:
                raise PdfIngestionError(
                    "encrypted PDF requires a valid explicit password"
                )
        count = len(reader.pages)
    except PdfIngestionError:
        raise
    except (PdfReadError, ValueError, OSError) as error:
        raise PdfIngestionError("malformed PDF structure") from error
    if count < 1 or count > max_pages:
        raise PdfIngestionError("PDF page count is empty or exceeds configured limit")
    if not isinstance(source_id, str) or not _SOURCE_ID.fullmatch(source_id):
        raise ValueError("source_id must be a namespaced stable identifier")
    if (
        not isinstance(version, str)
        or not version.strip()
        or version != version.strip()
    ):
        raise ValueError(
            "source version must be nonblank without surrounding whitespace"
        )
    try:
        acquired_at_normalized = datetime.fromisoformat(
            acquired_at.replace("Z", "+00:00")
        )
    except (AttributeError, ValueError) as error:
        raise ValueError("acquired_at must be timezone-aware ISO-8601") from error
    if (
        acquired_at_normalized.tzinfo is None
        or acquired_at_normalized.utcoffset() is None
    ):
        raise ValueError("acquired_at must be timezone-aware ISO-8601")
    acquired_at_value = (
        acquired_at_normalized.astimezone(UTC)
        .isoformat(timespec="microseconds")
        .replace("+00:00", "Z")
    )
    texts: list[str] = []
    page_states: list[str] = []
    warnings_seen = 0
    ocr_pages = 0
    for number, page in enumerate(reader.pages, 1):
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                text = page.extract_text(extraction_mode="layout") or ""
            warnings_seen += len(caught)
            text = _normalized_pdf_text(text)
            state = "extracted" if text.strip() else "empty"
        except (PdfReadError, ValueError, TypeError, KeyError, IndexError):
            text, state = "", "failed"
            warnings_seen += 1
        if state in {"empty", "failed"} and ocr_adapter is not None:
            try:
                text = _normalized_pdf_text(ocr_adapter.extract_page(content, number))
                state = "extracted" if text.strip() else "empty"
                if state == "extracted":
                    ocr_pages += 1
            except PdfOcrError:
                state = "failed"
                warnings_seen += 1
        texts.append(text)
        page_states.append(state)
    diagnostics = [
        "PDF text is untrusted data and was not executed.",
        "Declared source class is caller metadata and is not verified against content.",
    ]
    empty = page_states.count("empty")
    failed = page_states.count("failed")
    if ocr_pages:
        diagnostics.append(
            f"OCR extracted {ocr_pages} pages using the configured versioned adapter."
        )
    if empty or failed or warnings_seen:
        diagnostics.append(
            f"Partial extraction: {empty} empty pages, {failed} failed pages and {warnings_seen} parser warnings or failures."
        )
    chunks: list[SourceChunk] = []
    page_rows: list[PdfPage] = []
    cursor = 0
    for number, (text, extracted_state) in enumerate(
        zip(texts, page_states, strict=True), 1
    ):
        start, end = cursor, cursor + len(text.encode("utf-8"))
        if text.strip():
            for line_number, line_start, line_end, line_text in _normalized_line_spans(
                text
            ):
                if not line_text:
                    continue
                if len(chunks) >= _MAX_CHUNKS:
                    raise PdfIngestionError(
                        "PDF exceeds the 100000-chunk parser resource limit"
                    )
                locator = (
                    f"page:{number}"
                    if len(text.splitlines()) == 1
                    else f"page:{number}/line:{line_number}"
                )
                key = f"{digest}:{parser_version}:{locator}".encode()
                chunks.append(
                    SourceChunk(
                        "chunk:" + hashlib.sha256(key).hexdigest(),
                        source_id,
                        version,
                        digest,
                        parser_version,
                        number * 100_000 + line_number,
                        locator,
                        start + line_start,
                        start + line_end,
                        line_text,
                    )
                )
            if _INSTRUCTION_MARKERS.search(text):
                diagnostics.append(
                    f"Page {number} contains instruction-like source text; preserved as untrusted content."
                )
            state = extracted_state
        else:
            state = extracted_state
        page_rows.append(PdfPage(number, f"page:{number}", start, end, state))
        cursor = end + 1
    artifact = SourceArtifact(
        source_id,
        version,
        "application/pdf",
        acquired_at_value,
        declared_source_class,
        parser_version,
        content,
        digest,
        len(content),
    )
    source = IngestedSource(artifact, tuple(chunks), tuple(diagnostics), content)
    metadata = tuple(
        sorted(
            (str(k), str(v))
            for k, v in (reader.metadata or {}).items()
            if v is not None
        )
    )
    return IngestedPdf(
        source,
        tuple(page_rows),
        (
            "empty"
            if empty == len(texts) and not failed and not warnings_seen
            else "partial"
            if empty or failed or warnings_seen
            else "complete"
        ),
        metadata,
    )
