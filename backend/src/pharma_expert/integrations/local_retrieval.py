"""Deterministic lexical retrieval over already-ingested local source chunks."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal, Protocol

from pharma_expert.integrations.local_source import SourceChunk

_METHOD_VERSION = "lexical-token-overlap:1"
_TOKEN = re.compile(r"[^\W_]+", re.UNICODE)


@dataclass(frozen=True, slots=True)
class RetrievalHit:
    """A ranked text match; relevance does not qualify text as evidence."""

    chunk_id: str
    source_id: str
    source_version: str
    source_sha256: str
    parser_version: str
    locator: str
    byte_start: int
    byte_end: int
    text: str
    matched_terms: tuple[str, ...]
    score: int

    @property
    def content_trust(self) -> Literal["untrusted_source_data"]:
        return "untrusted_source_data"

    @property
    def instruction_authority(self) -> Literal["none"]:
        return "none"


@dataclass(frozen=True, slots=True)
class RetrievalResult:
    method_version: str
    query: str
    hits: tuple[RetrievalHit, ...]
    limitation: str = (
        "Lexical relevance is not evidence qualification or scientific validation."
    )


class LocalRetrievalAdapter(Protocol):
    """Replaceable retrieval port over immutable parsed source chunks."""

    method_version: str

    def retrieve(
        self, chunks: tuple[SourceChunk, ...], query: str, *, limit: int = 10
    ) -> RetrievalResult: ...


def retrieve_local_chunks(
    chunks: tuple[SourceChunk, ...], query: str, *, limit: int = 10
) -> RetrievalResult:
    """Return deterministic token-overlap matches from supplied local chunks."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be nonblank text")
    try:
        query_bytes = query.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ValueError("query must be valid UTF-8 text") from error
    if len(query_bytes) > 4096:
        raise ValueError("query exceeds the 4096-byte limit")
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 100:
        raise ValueError("limit must be an integer from 1 to 100")
    if not isinstance(chunks, tuple) or any(
        not isinstance(chunk, SourceChunk) for chunk in chunks
    ):
        raise TypeError("chunks must be a tuple of SourceChunk records")
    if len(chunks) > 10_000:
        raise ValueError("at most 10000 source chunks may be searched")

    terms = tuple(
        dict.fromkeys(
            token.casefold() for token in _TOKEN.findall(query) if len(token) >= 2
        )
    )
    if not terms:
        return RetrievalResult(_METHOD_VERSION, query, ())

    # Keep only the best `limit` hits while scanning. Sorting every matching
    # chunk makes a broad query allocate O(n) hit objects and then discard
    # almost all of them. A bounded heap keeps result memory proportional to
    # the caller-visible result size, even at the supported 10,000 chunk cap.
    import heapq

    best: list[tuple[int, tuple[int, ...], RetrievalHit]] = []
    for chunk in chunks:
        chunk_terms = set(token.casefold() for token in _TOKEN.findall(chunk.text))
        matched = tuple(term for term in terms if term in chunk_terms)
        if matched:
            hit = RetrievalHit(
                chunk.id,
                chunk.source_id,
                chunk.source_version,
                chunk.source_sha256,
                chunk.parser_version,
                chunk.locator,
                chunk.byte_start,
                chunk.byte_end,
                chunk.text,
                matched,
                len(matched),
            )
            # The root is the worst retained result: lower scores are worse,
            # and for a tie lexicographically larger IDs sort later.
            heapq.heappush(best, (hit.score, _reverse_sort_key(hit.chunk_id), hit))
            if len(best) > limit:
                heapq.heappop(best)

    ranked = sorted(
        (item[2] for item in best), key=lambda hit: (-hit.score, hit.chunk_id)
    )
    return RetrievalResult(_METHOD_VERSION, query, tuple(ranked))


def _reverse_sort_key(value: str) -> tuple[int, ...]:
    """Return a comparable key that reverses lexicographic order."""
    # A positive terminator makes a shorter prefix sort after its extension
    # once character values have been negated.
    return tuple(-ord(character) for character in value) + (1,)


@dataclass(frozen=True, slots=True)
class LexicalRetrievalAdapter:
    """Approved bounded lexical adapter; no index or vector dependency."""

    method_version: str = _METHOD_VERSION

    def retrieve(
        self, chunks: tuple[SourceChunk, ...], query: str, *, limit: int = 10
    ) -> RetrievalResult:
        result = retrieve_local_chunks(chunks, query, limit=limit)
        if result.method_version != self.method_version:
            raise ValueError("retrieval adapter method version is inconsistent")
        return result
