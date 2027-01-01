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


def _validate_document_request(
    *,
    source_id: object,
    version: object,
    acquired_at: object,
    content: object,
    max_bytes: object,
) -> str:
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes < 1:
        raise ValueError("max_bytes must be a positive integer")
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
    if not isinstance(acquired_at, str) or not acquired_at.strip():
        raise ValueError("acquired_at must be a timezone-aware ISO-8601 timestamp")
    try:
        acquired = datetime.fromisoformat(acquired_at.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(
            "acquired_at must be a timezone-aware ISO-8601 timestamp"
        ) from error
    if acquired.tzinfo is None or acquired.utcoffset() is None:
        raise ValueError("acquired_at must be a timezone-aware ISO-8601 timestamp")
    effective_max_bytes = min(max_bytes, MAX_DOCUMENT_BYTES)
    if (
        not isinstance(content, bytes)
        or not content
        or len(content) > effective_max_bytes
    ):
        raise ValueError(
            "document content is empty or exceeds the configured byte limit"
        )
    return (
        acquired.astimezone(UTC)
        .isoformat(timespec="microseconds")
        .replace("+00:00", "Z")
    )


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
    extraction_diagnostics: tuple[str, ...] = (),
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
        *extraction_diagnostics,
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
    _BLOCK_TAGS = {
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "p",
        "li",
        "th",
        "td",
        "caption",
        "blockquote",
        "pre",
        "dt",
        "dd",
        "address",
        "figcaption",
        "summary",
    }
    _CONTAINER_TAGS = {
        "html",
        "body",
        "div",
        "section",
        "article",
        "main",
        "aside",
        "header",
        "footer",
        "nav",
        "ul",
        "ol",
        "table",
        "tbody",
        "thead",
        "tfoot",
        "tr",
    }
    _HIDDEN_TAGS = {"script", "style", "noscript", "template"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[_Block] = []
        self.diagnostics: list[str] = []
        self._hidden_stack: list[str] = []
        self._active_tag: str | None = None
        self._active: list[str] = []
        self._active_index = 0
        self._counts: dict[str, int] = {}
        self._loose: list[str] = []
        self._loose_index = 0

    def _finish_active(self, *, incomplete: bool = False) -> None:
        if self._active_tag is None:
            return
        tag = self._active_tag
        self.blocks.append(
            _Block(f"html:{tag}:{self._active_index}", tag, "".join(self._active))
        )
        if incomplete:
            self.diagnostics.append(
                f"Unclosed HTML <{tag}> block was retained as partial extraction."
            )
        self._active_tag = None
        self._active = []

    def _flush_loose(self) -> None:
        text = "".join(self._loose)
        if text.strip():
            self._loose_index += 1
            self.blocks.append(_Block(f"html:text:{self._loose_index}", "text", text))
        self._loose = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self._HIDDEN_TAGS:
            self._hidden_stack.append(tag)
            return
        if self._hidden_stack:
            return
        if self._active_tag is None:
            if tag in self._CONTAINER_TAGS:
                self._flush_loose()
            if tag in self._BLOCK_TAGS:
                self._flush_loose()
                self._active_tag = tag
                self._active = []
                self._counts[tag] = self._counts.get(tag, 0) + 1
                self._active_index = self._counts[tag]

    def handle_endtag(self, tag: str) -> None:
        if self._hidden_stack:
            for index in range(len(self._hidden_stack) - 1, -1, -1):
                if self._hidden_stack[index] == tag:
                    del self._hidden_stack[index:]
                    break
            return
        if self._active_tag == tag:
            self._finish_active()
        elif self._active_tag is None and tag in self._CONTAINER_TAGS:
            self._flush_loose()

    def handle_data(self, data: str) -> None:
        if self._hidden_stack:
            return
        if self._active_tag is not None:
            self._active.append(data)
        else:
            self._loose.append(data)

    def close(self) -> None:
        super().close()
        if self._active_tag is not None:
            self._finish_active(incomplete=True)
        self._flush_loose()
        if self._hidden_stack:
            self.diagnostics.append(
                "Unclosed HTML active-content element; remaining content was ignored."
            )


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
    normalized_acquired_at = _validate_document_request(
        source_id=source_id,
        version=version,
        acquired_at=acquired_at,
        content=content,
        max_bytes=max_bytes,
    )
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
        acquired_at=normalized_acquired_at,
        content=content,
        declared_source_class=declared_source_class,
        media_type="text/html",
        blocks=tuple(parser.blocks),
        parser_version=PARSER_VERSION + "-html",
        extraction_diagnostics=tuple(parser.diagnostics),
    )


def _extract_docx_container_blocks(
    container: ElementTree.Element,
    namespace: dict[str, str],
    locator_prefix: str,
) -> list[_Block]:
    blocks: list[_Block] = []
    paragraph_index = 0
    table_index = 0
    for child in list(container):
        local_name = child.tag.rsplit("}", 1)[-1]
        if local_name == "p":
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
            blocks.append(
                _Block(f"{locator_prefix}:paragraph:{paragraph_index}", kind, text)
            )
        elif local_name == "tbl":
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
                        f"{locator_prefix}:table:{table_index}/row:{row_index}",
                        "table_row",
                        " | ".join(cells),
                    )
                )
    return blocks


def _extract_docx_auxiliary_parts(
    archive: zipfile.ZipFile,
    infos: list[zipfile.ZipInfo],
    namespace: dict[str, str],
) -> tuple[tuple[_Block, ...], tuple[str, ...]]:
    blocks: list[_Block] = []
    diagnostics: list[str] = []
    known_parts = {
        "word/footnotes.xml",
        "word/endnotes.xml",
        "word/comments.xml",
        "word/glossary/document.xml",
    }
    candidates = sorted(
        info.filename
        for info in infos
        if info.filename.endswith(".xml")
        and (
            info.filename.startswith(("word/header", "word/footer"))
            or info.filename in known_parts
        )
    )
    namespace_uri = namespace["w"]
    for name in candidates:
        try:
            root = ElementTree.fromstring(archive.read(name))
        except (
            KeyError,
            OSError,
            RuntimeError,
            NotImplementedError,
            zipfile.BadZipFile,
            ElementTree.ParseError,
        ):
            diagnostics.append(f"DOCX part {name} could not be parsed and was omitted.")
            continue

        part_blocks: list[_Block] = []
        if name.startswith(("word/header", "word/footer")):
            part_kind = "header" if name.startswith("word/header") else "footer"
            part_name = name.rsplit("/", 1)[-1].removesuffix(".xml")
            part_blocks.extend(
                _extract_docx_container_blocks(
                    root, namespace, f"docx:{part_kind}:{part_name}"
                )
            )
        elif name in {"word/footnotes.xml", "word/endnotes.xml"}:
            note_kind = "footnote" if "footnotes" in name else "endnote"
            for index, note in enumerate(
                root.findall(f".//w:{note_kind}", namespace), 1
            ):
                note_id = note.get("{" + namespace_uri + "}id") or str(index)
                part_blocks.extend(
                    _extract_docx_container_blocks(
                        note, namespace, f"docx:{note_kind}:{note_id}"
                    )
                )

        all_text = [
            node.text.strip()
            for node in root.findall(".//w:t", namespace)
            if node.text and node.text.strip()
        ]
        extracted_text = "".join(block.text for block in part_blocks)
        unextracted_text = [value for value in all_text if value not in extracted_text]
        if name in {"word/comments.xml", "word/glossary/document.xml"}:
            if all_text:
                diagnostics.append(
                    f"DOCX text in {name} was not extracted; source is partially extracted."
                )
        elif unextracted_text:
            diagnostics.append(
                f"Some DOCX text in {name} was not extracted; source is partially extracted."
            )
        blocks.extend(part_blocks)
    return tuple(blocks), tuple(diagnostics)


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
    normalized_acquired_at = _validate_document_request(
        source_id=source_id,
        version=version,
        acquired_at=acquired_at,
        content=content,
        max_bytes=max_bytes,
    )
    if (
        not isinstance(max_uncompressed_bytes, int)
        or isinstance(max_uncompressed_bytes, bool)
        or max_uncompressed_bytes < 1
    ):
        raise ValueError("max_uncompressed_bytes must be a positive integer")
    uncompressed_limit = min(
        max_uncompressed_bytes, MAX_DOCX_UNCOMPRESSED_BYTES
    )
    if not zipfile.is_zipfile(io.BytesIO(content)):
        raise ValueError("malformed or unsupported DOCX package")
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    auxiliary_blocks: tuple[_Block, ...] = ()
    extraction_diagnostics: tuple[str, ...] = ()
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            infos = archive.infolist()
            if (
                len(infos) > 10_000
                or sum(info.file_size for info in infos) > uncompressed_limit
            ):
                raise ValueError("DOCX exceeds the uncompressed resource limit")
            if any(
                info.filename.startswith("/") or ".." in info.filename.split("/")
                for info in infos
            ):
                raise ValueError("DOCX contains an unsafe package path")
            document = archive.read("word/document.xml")
            if len(document) > uncompressed_limit:
                raise ValueError("DOCX document XML exceeds the resource limit")
            root = ElementTree.fromstring(document)
            auxiliary_blocks, extraction_diagnostics = _extract_docx_auxiliary_parts(
                archive, infos, namespace
            )
    except (KeyError, zipfile.BadZipFile, ElementTree.ParseError) as error:
        raise ValueError("malformed DOCX package or document XML") from error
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
    blocks.extend(auxiliary_blocks)
    return _make_source(
        source_id=source_id,
        version=version,
        acquired_at=normalized_acquired_at,
        content=content,
        declared_source_class=declared_source_class,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        blocks=tuple(blocks),
        parser_version=PARSER_VERSION + "-docx",
        extraction_diagnostics=extraction_diagnostics,
    )
