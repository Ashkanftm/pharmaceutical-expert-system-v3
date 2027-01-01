"""Thread-safe, process-local registry for immutable ingested source versions."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from threading import RLock
from typing import Protocol, runtime_checkable
from uuid import uuid4

from .local_source import (
    IngestedSource,
    PatientSourceProcessingDisabledError,
    SourceChunk,
)


class SourceVersionConflictError(ValueError):
    """The same source version was registered with different source content."""


@dataclass(frozen=True, slots=True)
class SourceIngestionEvent:
    """One act of accepting or recognizing a source artifact version."""

    event_id: str
    occurred_at: str
    source_id: str
    source_version: str
    source_sha256: str
    outcome: str


@dataclass(frozen=True, slots=True)
class SourceRegistration:
    """Result of registering or finding an immutable source version."""

    source: IngestedSource
    predecessor_version: str | None
    created: bool
    ingestion_event: SourceIngestionEvent
    status: str = "current"
    ingestion_status: str | None = None


@runtime_checkable
class SourcePersistence(Protocol):
    """Persistence operations needed to restore and update the registry."""

    def list_source_versions(
        self, source_id: str | None = None
    ) -> tuple[tuple[IngestedSource, str | None], ...]: ...

    def list_source_events(
        self, source_id: str | None = None
    ) -> tuple[SourceIngestionEvent, ...]: ...

    def persist_source_registration(
        self,
        source: IngestedSource,
        predecessor_version: str | None,
        event: SourceIngestionEvent,
    ) -> tuple[bool, str | None]: ...

    def append_source_event(self, event: SourceIngestionEvent) -> None: ...

    def source_status(self, source_id: str, version: str) -> str: ...

    def set_source_status(
        self, source_id: str, version: str, status: str, reason: str = ""
    ) -> None: ...

    def source_ingestion_state(
        self, source_id: str, version: str
    ) -> tuple[str, int] | None: ...


def _valid_source_chunks(chunks: object) -> bool:
    if not isinstance(chunks, tuple) or any(
        not isinstance(chunk, SourceChunk) for chunk in chunks
    ):
        return False
    chunk_ids: list[str] = []
    locators: list[str] = []
    ordinals: set[int] = set()
    previous_end_by_scope: dict[str, int] = {}
    for chunk in chunks:
        if (
            not isinstance(chunk.id, str)
            or not chunk.id.strip()
            or not isinstance(chunk.ordinal, int)
            or isinstance(chunk.ordinal, bool)
            or chunk.ordinal < 0
            or chunk.ordinal in ordinals
            or not isinstance(chunk.locator, str)
            or not chunk.locator.strip()
            or not isinstance(chunk.byte_start, int)
            or isinstance(chunk.byte_start, bool)
            or chunk.byte_start < 0
            or not isinstance(chunk.byte_end, int)
            or isinstance(chunk.byte_end, bool)
            or chunk.byte_end <= chunk.byte_start
            or not isinstance(chunk.text, str)
            or not chunk.text.strip()
        ):
            return False
        page_scope = re.match(r"^(page:[1-9][0-9]*)(?:/|$)", chunk.locator)
        offset_scope = page_scope.group(1) if page_scope else "document"
        if chunk.byte_start < previous_end_by_scope.get(offset_scope, -1):
            return False
        previous_end_by_scope[offset_scope] = chunk.byte_end
        chunk_ids.append(chunk.id)
        locators.append(chunk.locator)
        ordinals.add(chunk.ordinal)
    return len(chunk_ids) == len(set(chunk_ids)) and len(locators) == len(set(locators))


class LocalSourceRegistry:
    """Retain explicitly ingested artifacts and chunks for this process lifetime.

    Exact repeats of a source ID/version/digest are idempotent. A source version
    cannot be rebound to different bytes. A new version is retained alongside
    prior versions and records the last registered version as its predecessor.
    This registry makes no evidence qualification decision.
    """

    def __init__(self, persistence: SourcePersistence | None = None) -> None:
        self._lock = RLock()
        self._persistence = persistence
        self._versions: dict[tuple[str, str], SourceRegistration] = {}
        self._latest: dict[str, str] = {}
        self._events: list[SourceIngestionEvent] = []
        if persistence is not None:
            self._refresh_persistence()

    def _refresh_persistence(self) -> None:
        """Reconcile this process cache with persisted versions and events."""
        if self._persistence is None:
            return
        metadata_loader = getattr(
            self._persistence, "list_source_version_metadata", None
        )
        restored_versions = (
            metadata_loader(None)
            if callable(metadata_loader)
            else self._persistence.list_source_versions(None)
        )
        for source, predecessor in restored_versions:
            key = (source.artifact.source_id, source.artifact.version)
            existing = self._versions.get(key)
            if (
                existing is not None
                and existing.source.artifact.content
                and not source.artifact.content
                and existing.source.artifact.sha256 == source.artifact.sha256
                and existing.source.artifact.parser_version
                == source.artifact.parser_version
            ):
                source = existing.source
            elif (
                existing is not None
                and existing.source.chunks
                and not source.chunks
                and existing.source.artifact.sha256 == source.artifact.sha256
                and existing.source.artifact.parser_version
                == source.artifact.parser_version
            ):
                source = IngestedSource(
                    source.artifact,
                    existing.source.chunks,
                    source.diagnostics,
                    source.raw_artifact,
                )
            status = self._persistence.source_status(*key)
            registration = SourceRegistration(
                source,
                predecessor,
                existing.created if existing is not None else False,
                existing.ingestion_event
                if existing is not None
                else self._event(source, "restored"),
                status,
                (
                    state[0]
                    if (state := self._persistence.source_ingestion_state(*key))
                    is not None
                    else None
                ),
            )
            self._versions[key] = registration
            current = self._latest.get(source.artifact.source_id)
            if (
                current is None
                or source.artifact.acquired_at
                >= self._versions[
                    (source.artifact.source_id, current)
                ].source.artifact.acquired_at
            ):
                self._latest[source.artifact.source_id] = source.artifact.version
        local_event_ids = {event.event_id for event in self._events}
        self._events.extend(
            event
            for event in self._persistence.list_source_events(None)
            if event.event_id not in local_event_ids
        )

    def register(self, source: IngestedSource) -> SourceRegistration:
        if not isinstance(source, IngestedSource):
            raise TypeError("source must be an IngestedSource")
        if source.artifact.declared_source_class == "patient":
            raise PatientSourceProcessingDisabledError(
                "patient source processing is disabled pending verified technical controls"
            )
        # The source is built by the selected parser before it reaches the
        # registry. Re-parsing here doubled full-corpus CPU and memory use.
        # Validate immutable artifact identity and chunk provenance in place;
        # parser output is pinned by its version and covered by parser tests.
        if source.artifact.media_type == "application/pdf":
            from .pdf_source import is_supported_pdf_parser_version

            if not is_supported_pdf_parser_version(source.artifact.parser_version):
                raise ValueError("PDF parser version is unsupported")
        elif source.artifact.media_type in {
            "text/html",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        }:
            from .document_source import PARSER_VERSION

            suffix = "-html" if source.artifact.media_type == "text/html" else "-docx"
            if source.artifact.parser_version != PARSER_VERSION + suffix:
                raise ValueError("document parser version is unsupported")
        else:
            if source.artifact.parser_version != "plain-text-lines:1":
                raise ValueError("text parser version is unsupported")
        if (
            source.artifact.sha256
            != hashlib.sha256(source.artifact.content).hexdigest()
            or source.artifact.byte_size != len(source.artifact.content)
            or not _valid_source_chunks(source.chunks)
            or any(
                chunk.source_id != source.artifact.source_id
                or chunk.source_version != source.artifact.version
                or chunk.source_sha256 != source.artifact.sha256
                or chunk.parser_version != source.artifact.parser_version
                for chunk in source.chunks
            )
            or (source.raw_artifact and source.raw_artifact != source.artifact.content)
        ):
            raise ValueError("source artifact or chunks failed integrity validation")
        if (
            not isinstance(source.diagnostics, tuple)
            or any(
                not isinstance(item, str) or not item.strip()
                for item in source.diagnostics
            )
            or len(source.diagnostics) > 100
        ):
            raise ValueError("source ingestion diagnostics are invalid")
        key = (source.artifact.source_id, source.artifact.version)
        with self._lock:
            existing = self._versions.get(key)
            if (
                existing is not None
                and self._persistence is not None
                and len(existing.source.artifact.content)
                != existing.source.artifact.byte_size
            ):
                self.get(*key)
                existing = self._versions.get(key)
            if existing is not None:
                if existing.source.artifact.sha256 != source.artifact.sha256:
                    raise SourceVersionConflictError(
                        "source version is already bound to different content"
                    )
                if existing.source.artifact.content != source.artifact.content:
                    raise SourceVersionConflictError(
                        "source version digest collision detected"
                    )
                event = self._event(source, "duplicate")
                if self._persistence is not None:
                    self._persistence.append_source_event(event)
                self._events.append(event)
                return SourceRegistration(
                    existing.source,
                    existing.predecessor_version,
                    False,
                    event,
                    existing.status,
                    existing.ingestion_status,
                )

            predecessor = self._latest.get(source.artifact.source_id)
            if predecessor is not None:
                previous = self._versions[(source.artifact.source_id, predecessor)]
                if source.artifact.acquired_at < previous.source.artifact.acquired_at:
                    raise ValueError(
                        "a new source version cannot precede the latest registered version"
                    )
            event = self._event(source, "created")
            registration = SourceRegistration(source, predecessor, True, event)
            if self._persistence is not None:
                try:
                    created, persisted_predecessor = (
                        self._persistence.persist_source_registration(
                            source, predecessor, event
                        )
                    )
                    predecessor = persisted_predecessor
                except ValueError as error:
                    if "different content" in str(error):
                        raise SourceVersionConflictError(str(error)) from error
                    raise
                if not created:
                    persisted = self._persistence.list_source_versions(
                        source.artifact.source_id
                    )
                    match = next(
                        (
                            item
                            for item in persisted
                            if item[0].artifact.version == source.artifact.version
                        ),
                        None,
                    )
                    if (
                        match is not None
                        and match[0].artifact.content != source.artifact.content
                    ):
                        raise SourceVersionConflictError(
                            "source version is already bound to different content"
                        )
                    if match is not None:
                        persisted_status = self._persistence.source_status(
                            source.artifact.source_id,
                            source.artifact.version,
                        )
                        registration = SourceRegistration(
                            match[0], match[1], False, event, persisted_status
                        )
                if predecessor != registration.predecessor_version:
                    registration = SourceRegistration(
                        registration.source,
                        predecessor,
                        registration.created,
                        registration.ingestion_event,
                        registration.status,
                    )
            self._events.append(event)
            self._versions[key] = registration
            # A newly accepted version supersedes its predecessor for current
            # applicability while preserving the immutable predecessor record.
            if predecessor is not None:
                previous_key = (source.artifact.source_id, predecessor)
                prior_registration: SourceRegistration | None = self._versions.get(
                    previous_key
                )
                if (
                    prior_registration is not None
                    and prior_registration.status == "current"
                ):
                    persisted_status = "superseded"
                    if self._persistence is not None:
                        persisted_status = self._persistence.source_status(
                            *previous_key
                        )
                    self._versions[previous_key] = SourceRegistration(
                        prior_registration.source,
                        prior_registration.predecessor_version,
                        prior_registration.created,
                        prior_registration.ingestion_event,
                        persisted_status,
                        prior_registration.ingestion_status,
                    )
            registration = self._versions.get(key, registration)
            self._latest[source.artifact.source_id] = source.artifact.version
            return registration

    def withdraw(
        self, source_id: str, version: str, *, reason: str = ""
    ) -> SourceRegistration:
        with self._lock:
            self._refresh_persistence()
            registration = self._versions.get((source_id, version))
            if registration is None:
                raise KeyError("registered source version not found")
            if self._persistence is not None:
                self._persistence.set_source_status(
                    source_id, version, "withdrawn", reason
                )
            updated = SourceRegistration(
                registration.source,
                registration.predecessor_version,
                False,
                registration.ingestion_event,
                "withdrawn",
                registration.ingestion_status,
            )
            self._versions[(source_id, version)] = updated
            return updated

    def latest_version(self, source_id: str) -> str | None:
        """Return the latest version ID without loading its artifact bytes."""
        with self._lock:
            self._refresh_persistence()
            return self._latest.get(source_id)

    def latest(self, source_id: str) -> IngestedSource | None:
        """Return the latest version, materializing its bytes and chunks on demand."""
        version = self.latest_version(source_id)
        return self.get(source_id, version) if version is not None else None

    def get(self, source_id: str, version: str) -> IngestedSource | None:
        with self._lock:
            self._refresh_persistence()
            key = (source_id, version)
            registration = self._versions.get(key)
            if registration is None:
                return None
            source = registration.source
            if len(source.artifact.content) != source.artifact.byte_size:
                loader = (
                    getattr(self._persistence, "get_source", None)
                    if self._persistence is not None
                    else None
                )
                if not callable(loader):
                    raise ValueError("persisted source content loader is unavailable")
                loaded = loader(source_id, version)
                if loaded is None:
                    return None
                source = loaded[0] if isinstance(loaded, tuple) else loaded
                if (
                    source.artifact.source_id != source_id
                    or source.artifact.version != version
                    or source.artifact.sha256 != registration.source.artifact.sha256
                    or source.artifact.parser_version
                    != registration.source.artifact.parser_version
                    or source.artifact.byte_size
                    != registration.source.artifact.byte_size
                    or len(source.artifact.content) != source.artifact.byte_size
                ):
                    raise ValueError(
                        "persisted source materialization failed integrity validation"
                    )
                self._versions[key] = SourceRegistration(
                    source,
                    registration.predecessor_version,
                    registration.created,
                    registration.ingestion_event,
                    registration.status,
                    registration.ingestion_status,
                )
            return source

    def registration_metadata(
        self, source_id: str, version: str
    ) -> SourceRegistration | None:
        """Return lifecycle/ingestion metadata without materializing source bytes."""
        with self._lock:
            self._refresh_persistence()
            key = (source_id, version)
            registration = self._versions.get(key)
            if registration is None or self._persistence is None:
                return registration
            persisted_status = self._persistence.source_status(*key)
            ingestion_state = self._persistence.source_ingestion_state(*key)
            ingestion_status = (
                ingestion_state[0] if ingestion_state is not None else None
            )
            if (
                persisted_status == registration.status
                and ingestion_status == registration.ingestion_status
            ):
                return registration
            updated = SourceRegistration(
                registration.source,
                registration.predecessor_version,
                registration.created,
                registration.ingestion_event,
                persisted_status,
                ingestion_status,
            )
            self._versions[key] = updated
            return updated

    def registration(self, source_id: str, version: str) -> SourceRegistration | None:
        """Return immutable version metadata and materialize the requested source."""
        registration = self.registration_metadata(source_id, version)
        if registration is None:
            return None
        self.get(source_id, version)
        with self._lock:
            return self._versions.get((source_id, version))

    def list_versions(self, source_id: str) -> tuple[SourceRegistration, ...]:
        with self._lock:
            self._refresh_persistence()
            return tuple(
                refreshed
                for (registered_source_id, version) in self._versions
                if registered_source_id == source_id
                if (refreshed := self.registration(source_id, version)) is not None
            )

    def list_ingestion_events(
        self, source_id: str | None = None
    ) -> tuple[SourceIngestionEvent, ...]:
        """Return immutable registration history in event order."""
        with self._lock:
            self._refresh_persistence()
            if source_id is None:
                return tuple(self._events)
            return tuple(
                event for event in self._events if event.source_id == source_id
            )

    @staticmethod
    def _event(source: IngestedSource, outcome: str) -> SourceIngestionEvent:
        return SourceIngestionEvent(
            str(uuid4()),
            datetime.now(UTC).isoformat(timespec="microseconds").replace("+00:00", "Z"),
            source.artifact.source_id,
            source.artifact.version,
            source.artifact.sha256,
            outcome,
        )
