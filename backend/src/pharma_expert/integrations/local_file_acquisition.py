"""Bounded acquisition of an explicitly selected local source file."""

from __future__ import annotations

import os
import stat
from datetime import UTC, datetime
from pathlib import Path

from .local_source import IngestedSource, ingest_local_pdf, ingest_local_text
from .pdf_ocr import PdfPageOcrAdapter


def acquire_local_file(
    *,
    path: str | Path,
    allowed_root: str | Path,
    source_id: str,
    version: str,
    media_type: str,
    declared_source_class: str = "scientific",
    acquired_at: str | None = None,
    max_bytes: int = 128 * 1024 * 1024,
    ocr_adapter: PdfPageOcrAdapter | None = None,
) -> IngestedSource:
    """Read and ingest one regular file under an explicit trusted corpus root.

    The selected path is resolved before use, so traversal and symlinks that
    escape ``allowed_root`` are rejected. Reads are bounded and short/changed
    reads fail visibly. This adapter does not recurse or fetch network sources.
    """
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes < 1:
        raise ValueError("max_bytes must be a positive integer")
    root = Path(allowed_root).expanduser().resolve(strict=True)
    selected = Path(path).expanduser()
    if not selected.is_absolute():
        selected = root / selected
    resolved = selected.resolve(strict=True)
    try:
        resolved.relative_to(root)
    except ValueError as error:
        raise ValueError("source path must remain beneath allowed_root") from error
    if not resolved.is_file():
        raise ValueError("source path must name a regular file")
    with resolved.open("rb") as handle:
        before = os.fstat(handle.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("source path must name a regular file")
        if before.st_size < 1:
            raise ValueError("source file must not be empty")
        if before.st_size > max_bytes:
            raise ValueError("source file exceeds the configured byte limit")
        content = handle.read(max_bytes + 1)
        after = os.fstat(handle.fileno())
    before_identity = (
        before.st_dev,
        before.st_ino,
        before.st_size,
        before.st_mtime_ns,
        before.st_ctime_ns,
    )
    after_identity = (
        after.st_dev,
        after.st_ino,
        after.st_size,
        after.st_mtime_ns,
        after.st_ctime_ns,
    )
    if len(content) != before.st_size or after_identity != before_identity:
        raise ValueError("source file changed or was interrupted during acquisition")
    timestamp = acquired_at or datetime.now(UTC).isoformat().replace("+00:00", "Z")
    ingestion_limit = (
        max_bytes
        if media_type
        in {
            "application/pdf",
            "text/html",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        }
        else min(max_bytes, 1_048_576)
    )
    if media_type == "application/pdf":
        return ingest_local_pdf(
            source_id=source_id,
            version=version,
            acquired_at=timestamp,
            content=content,
            declared_source_class=declared_source_class,
            max_bytes=ingestion_limit,
            ocr_adapter=ocr_adapter,
        )
    if ocr_adapter is not None:
        raise ValueError("OCR adapters are supported only for PDF source files")
    return ingest_local_text(
        source_id=source_id,
        version=version,
        acquired_at=timestamp,
        content=content,
        media_type=media_type,
        declared_source_class=declared_source_class,
        max_bytes=ingestion_limit,
    )


def acquire_local_pdf(
    *,
    path: str | Path,
    allowed_root: str | Path,
    source_id: str,
    version: str,
    acquired_at: str | None = None,
    declared_source_class: str = "scientific",
    max_bytes: int = 128 * 1024 * 1024,
    ocr_adapter: PdfPageOcrAdapter | None = None,
) -> IngestedSource:
    """Acquisition adapter named for a common source artifact format."""
    return acquire_local_file(
        path=path,
        allowed_root=allowed_root,
        source_id=source_id,
        version=version,
        acquired_at=acquired_at,
        declared_source_class=declared_source_class,
        max_bytes=max_bytes,
        media_type="application/pdf",
        ocr_adapter=ocr_adapter,
    )
