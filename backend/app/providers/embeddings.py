"""Embedding provider — OpenAI.

Kept as plain functions on purpose. Swapping providers is a one-file change;
introducing a `Provider` ABC before that's needed would be premature.
"""
from __future__ import annotations

from openai import AsyncOpenAI

from app.config import settings

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        if not settings.openai_api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Add it to .env before ingesting or asking."
            )
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


async def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of texts. Returns a vector per input, in input order."""
    if not texts:
        return []
    client = _get_client()
    resp = await client.embeddings.create(model=settings.embedding_model, input=texts)
    # OpenAI returns items in the same order as the input.
    return [item.embedding for item in resp.data]


async def embed_query(text: str) -> list[float]:
    [vec] = await embed_texts([text])
    return vec
