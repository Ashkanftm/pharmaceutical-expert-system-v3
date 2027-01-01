"""Bounded HTML and DOCX text extraction with stable structural locators."""

from __future__ import annotations

import hashlib
import io
import re
import zipfile
from dataclasses import dataclass
from datetime import UTC, datetime
from html.parser import HTMLParser
from xml.etree import ElementTree

from .local_source import (
    IngestedSource,
    PatientSourceProcessingDisabledError,
    SourceArtifact,
    SourceChunk,
)

PARSER_VERSION = "document-structure:1"
MAX_DOCUMENT_BYTES = 64 * 1024 * 1024
MAX_DOCX_UNCOMPRESSED_BYTES = 128 * 1024 * 1024
MAX_CHUNKS = 100_000
_SOURCE_ID = re.compile(r"^[a-z][a-z0-9_]*:[A-Za-z0-9][A-Za-z0-9._~-]{0,127}$")


@dataclass(frozen=True, slots=True)
class _Block:
    locator: str
    kind: str
    text: str


def _validate_declared_source_class(value: object) -> str:
    if value == "patient":
        raise PatientSourceProcessingDisabledError(
            "patient source processing is disabled pending verified technical controls"
        )
    if not isinstance(value, str) or value not in {"scientific", "synthetic_test"}:
        raise ValueError("declared_source_class is unsupported")
    return value


def _make_source(
    *,
    source_id: str,
    version: str,
    acquired_at: str,
    content: bytes,
    declared_source_class: str,
    media_type: str,
    blocks: tuple[_Block, ...],
    parser_version: str,
) -> IngestedSource:
    declared_source_class = _validate_declared_source_class(declared_source_class)
    if not _SOURCE_ID.fullmatch(source_id):
        raise ValueError("source_id must be a namespaced stable identifier")
    if not version.strip() or version != version.strip():
        raise ValueError(
            "source version must be nonblank without surrounding whitespace"
        )
    if not acquired_at.strip():
        raise ValueError("acquired_at must be a timezone-aware ISO-8601 timestamp")
    try:
        acquired = datetime.fromisoformat(acquired_at.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(
            "acquired_at must be a timezone-aware ISO-8601 timestamp"
        ) from error
    if acquired.tzinfo is None or acquired.utcoffset() is None:
        raise ValueError("acquired_at must be a timezone-aware ISO-8601 timestamp")
    if len(content) > MAX_DOCUMENT_BYTES:
        raise ValueError("document exceeds the configured byte limit")
    digest = hashlib.sha256(content).hexdigest()
    chunks: list[SourceChunk] = []
    cursor = 0
    diagnostics = [
        "Document content is untrusted data and was not executed.",
        "Declared source class is caller metadata and is not verified against content.",
    ]
    for block in blocks:
        text = " ".join(block.text.split())
        if not text:
            continue
        if len(chunks) >= MAX_CHUNKS:
            raise ValueError("document exceeds the parser chunk limit")
        encoded = text.encode("utf-8")
        start, end = cursor, cursor + len(encoded)
        chunks.append(
            SourceChunk(
                "chunk:"
                + hashlib.sha256(
                    f"{digest}:{parser_version}:{block.locator}".encode()
                ).hexdigest(),
                source_id,
                version,
                digest,
                parser_version,
                len(chunks),
                block.locator,
                start,
                end,
                text,
            )
        )
        cursor = end + 1
    if not chunks:
        diagnostics.append("Document extraction produced no indexable text blocks.")
    artifact = SourceArtifact(
        source_id,
        version,
        media_type,
        acquired.astimezone(UTC)
        .isoformat(timespec="microseconds")
        .replace("+00:00", "Z"),
        declared_source_class,
        parser_version,
        content,
        digest,
        len(content),
    )
    return IngestedSource(artifact, tuple(chunks), tuple(diagnostics), content)


class _HtmlBlocks(HTMLParser):
    _BLOCK_TAGS = {"h1", "h2", "h3", "h4", "p", "li", "th", "td", "caption"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[_Block] = []
        self._hidden = 0
        self._active_tag: str | None = None
        self._active: list[str] = []
        self._active_index = 0
        self._counts: dict[str, int] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript", "template"}:
            self._hidden += 1
        if self._hidden == 0 and tag in self._BLOCK_TAGS and self._active_tag is None:
            self._active_tag = tag
            self._active = []
            self._counts[tag] = self._counts.get(tag, 0) + 1
            self._active_index = self._counts[tag]

    def handle_endtag(self, tag: str) -> None:
        if self._active_tag == tag:
            self.blocks.append(
                _Block(f"html:{tag}:{self._active_index}", tag, "".join(self._active))
            )
            self._active_tag = None
            self._active = []
        if tag in {"script", "style", "noscript", "template"} and self._hidden:
            self._hidden -= 1

    def handle_data(self, data: str) -> None:
        if self._hidden == 0 and self._active_tag is not None:
            self._active.append(data)


def ingest_html_bytes(
    *,
    source_id: str,
    version: str,
    acquired_at: str,
    content: bytes,
    declared_source_class: str = "scientific",
    max_bytes: int = MAX_DOCUMENT_BYTES,
) -> IngestedSource:
    declared_source_class = _validate_declared_source_class(declared_source_class)
    if not isinstance(content, bytes) or not content or len(content) > max_bytes:
        raise ValueError("HTML content is empty or exceeds the configured byte limit")
    try:
        text = content.decode("utf-8-sig", errors="strict")
    except UnicodeDecodeError as error:
        raise ValueError("HTML document is not valid UTF-8") from error
    parser = _HtmlBlocks()
    try:
        parser.feed(text)
        parser.close()
    except Exception as error:
        raise ValueError("HTML parsing failed") from error
    return _make_source(
        source_id=source_id,
        version=version,
        acquired_at=acquired_at,
        content=content,
        declared_source_class=declared_source_class,
        media_type="text/html",
        blocks=tuple(parser.blocks),
        parser_version=PARSER_VERSION + "-html",
    )


def ingest_docx_bytes(
    *,
    source_id: str,
    version: str,
    acquired_at: str,
    content: bytes,
    declared_source_class: str = "scientific",
    max_bytes: int = MAX_DOCUMENT_BYTES,
    max_uncompressed_bytes: int = MAX_DOCX_UNCOMPRESSED_BYTES,
) -> IngestedSource:
    declared_source_class = _validate_declared_source_class(declared_source_class)
    if not isinstance(content, bytes) or not content or len(content) > max_bytes:
        raise ValueError("DOCX content is empty or exceeds the configured byte limit")
    if not zipfile.is_zipfile(io.BytesIO(content)):
        raise ValueError("malformed or unsupported DOCX package")
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            infos = archive.infolist()
            if (
                len(infos) > 10_000
                or sum(info.file_size for info in infos) > max_uncompressed_bytes
            ):
                raise ValueError("DOCX exceeds the uncompressed resource limit")
            if any(
                info.filename.startswith("/") or ".." in info.filename.split("/")
                for info in infos
            ):
                raise ValueError("DOCX contains an unsafe package path")
            document = archive.read("word/document.xml")
            if len(document) > max_uncompressed_bytes:
                raise ValueError("DOCX document XML exceeds the resource limit")
            root = ElementTree.fromstring(document)
    except (KeyError, zipfile.BadZipFile, ElementTree.ParseError) as error:
        raise ValueError("malformed DOCX package or document XML") from error
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    blocks: list[_Block] = []
    body = root.find("./w:body", namespace)
    if body is None:
        raise ValueError("DOCX body element is missing")
    paragraph_index = 0
    table_index = 0
    for child in body:
        if child.tag == "{" + namespace["w"] + "}p":
            paragraph_index += 1
            text = "".join(
                node.text or "" for node in child.findall(".//w:t", namespace)
            )
            style = child.find("./w:pPr/w:pStyle", namespace)
            style_name = (
                style.get("{" + namespace["w"] + "}val") if style is not None else ""
            )
            kind = (
                "heading"
                if style_name and style_name.lower().startswith("heading")
                else "paragraph"
            )
            blocks.append(_Block(f"docx:paragraph:{paragraph_index}", kind, text))
        elif child.tag == "{" + namespace["w"] + "}tbl":
            table_index += 1
            for row_index, row in enumerate(child.findall("./w:tr", namespace), 1):
                cells = [
                    " ".join(
                        "".join(
                            node.text or ""
                            for node in cell.findall(".//w:t", namespace)
                        ).split()
                    )
                    for cell in row.findall("./w:tc", namespace)
                ]
                blocks.append(
                    _Block(
                        f"docx:table:{table_index}/row:{row_index}",
                        "table_row",
                        " | ".join(cells),
                    )
                )
    return _make_source(
        source_id=source_id,
        version=version,
        acquired_at=acquired_at,
        content=content,
        declared_source_class=declared_source_class,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        blocks=tuple(blocks),
        parser_version=PARSER_VERSION + "-docx",
    )
