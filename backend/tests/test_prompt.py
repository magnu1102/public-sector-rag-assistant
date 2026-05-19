"""Pure tests for prompt construction and answer parsing."""
from __future__ import annotations

import uuid

from app.generation.answerer import _is_refusal, _parse_citations
from app.generation.prompt import REFUSAL_TEXT, build_user_message
from app.schemas import RetrievedChunk


def _chunk(
    idx: int,
    title: str,
    content: str,
    section: str | None = None,
    page: int | None = None,
) -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id=uuid.uuid4(),
        document_id=uuid.uuid4(),
        document_title=title,
        organization="Test Org",
        source_url="https://example.test/x",
        section=section,
        page=page,
        chunk_index=idx,
        score=0.9,
        content=content,
    )


def test_user_message_numbers_excerpts_and_includes_question() -> None:
    chunks = [
        _chunk(0, "Doc A", "First excerpt body."),
        _chunk(0, "Doc B", "Second excerpt body.", section="Intro"),
    ]
    msg = build_user_message("What is in the docs?", chunks)
    assert "[1] Doc A" in msg
    assert "[2] Doc B" in msg
    assert "section: Intro" in msg
    assert "What is in the docs?" in msg
    assert REFUSAL_TEXT in msg  # repeated as a reminder


def test_user_message_includes_page_when_available() -> None:
    chunk = _chunk(0, "PDF Doc", "Excerpt body.", page=4)
    msg = build_user_message("Where?", [chunk])

    assert "page: 4" in msg


def test_user_message_handles_empty_chunks() -> None:
    msg = build_user_message("hello?", [])
    assert "(no excerpts retrieved)" in msg


def test_parse_citations_dedupes_and_clamps() -> None:
    answer = "First claim [1]. Second claim [2][1]. Out of range [9]. Repeat [2]."
    assert _parse_citations(answer, n_excerpts=3) == [1, 2]


def test_parse_citations_empty_when_no_markers() -> None:
    assert _parse_citations("plain answer without citations", 5) == []


def test_is_refusal_matches_canonical_text_case_insensitive() -> None:
    assert _is_refusal(REFUSAL_TEXT)
    assert _is_refusal(REFUSAL_TEXT.lower())
    assert _is_refusal("  " + REFUSAL_TEXT + "  ")
    assert not _is_refusal("Sure, here's an answer [1].")
