"""Orchestrates retrieve -> guard -> prompt -> LLM -> parse for `/ask`."""
from __future__ import annotations

import re

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.generation.prompt import REFUSAL_TEXT, SYSTEM_PROMPT, build_user_message
from app.providers.embeddings import embed_query
from app.providers.llm import generate
from app.retrieval.search import search
from app.schemas import AskResponse, RetrievedChunk

_CITATION_RE = re.compile(r"\[(\d+)\]")


def _parse_citations(answer: str, n_excerpts: int) -> list[int]:
    """Extract `[n]` markers, deduplicate while preserving first-seen order, clamp to range."""
    seen: list[int] = []
    for m in _CITATION_RE.finditer(answer):
        n = int(m.group(1))
        if 1 <= n <= n_excerpts and n not in seen:
            seen.append(n)
    return seen


def _is_refusal(answer: str) -> bool:
    return REFUSAL_TEXT.strip().lower() in answer.strip().lower()


async def answer_question(session: AsyncSession, question: str) -> AskResponse:
    query_vec = await embed_query(question)
    chunks: list[RetrievedChunk] = await search(
        session, query_vec, top_k=settings.top_k
    )

    # Guard 1: similarity floor. Don't even ask the LLM if nothing scored.
    if not chunks or chunks[0].score < settings.min_score:
        return AskResponse(
            answer=REFUSAL_TEXT,
            refused=True,
            citations=[],
            sources=chunks,
        )

    user_msg = build_user_message(question, chunks)
    raw = await generate(SYSTEM_PROMPT, user_msg)

    refused = _is_refusal(raw)
    citations = [] if refused else _parse_citations(raw, len(chunks))
    return AskResponse(
        answer=raw,
        refused=refused,
        citations=citations,
        sources=chunks,
    )
