"""Grounded-prompt construction and the canonical refusal string.

Both the LLM (via the system prompt) and the deterministic similarity-floor
guard in `answerer.py` use the same `REFUSAL_TEXT`, so the eval harness can
detect refusals with a simple string match.
"""
from __future__ import annotations

from app.schemas import RetrievedChunk

REFUSAL_TEXT = "I don't have enough source support to answer that."

SYSTEM_PROMPT = f"""You are a careful assistant for questions about public-sector documents.

You will be given a numbered list of source excerpts and a user question.

Strict rules:
1. Answer ONLY using information that is explicitly present in the numbered excerpts.
2. Cite every factual claim with bracketed excerpt numbers like [1], [2]. Multiple citations are allowed: [1][3].
3. Do NOT invent or infer document names, dates, organizations, legal requirements, or recommendations that are not in the excerpts.
4. If the excerpts do not contain enough information to answer the question, reply with EXACTLY this text and nothing else:
{REFUSAL_TEXT}
5. Keep the answer concise. Match the language of the question (Norwegian or English).
6. If the user asks for an opinion, recommendation, or prediction, decline using rule 4 — those are not facts in the excerpts.
"""


def _format_excerpt(idx: int, chunk: RetrievedChunk) -> str:
    """Render a single numbered excerpt with a compact header line."""
    org = chunk.organization or "unknown source"
    section = f", section: {chunk.section}" if chunk.section else ""
    page = f", page: {chunk.page}" if chunk.page is not None else ""
    header = f"[{idx}] {chunk.document_title} — {org}{section}{page}"
    return f"{header}\n{chunk.content.strip()}"


def build_user_message(question: str, chunks: list[RetrievedChunk]) -> str:
    """Build the user-turn payload: numbered excerpts followed by the question."""
    if not chunks:
        excerpts_block = "(no excerpts retrieved)"
    else:
        excerpts_block = "\n\n".join(
            _format_excerpt(i + 1, c) for i, c in enumerate(chunks)
        )
    return (
        f"Source excerpts:\n\n{excerpts_block}\n\n"
        f"Question: {question.strip()}\n\n"
        f"Answer using only the excerpts above. Cite excerpts inline as [n]. "
        f"If the excerpts do not support an answer, reply exactly: {REFUSAL_TEXT}"
    )
