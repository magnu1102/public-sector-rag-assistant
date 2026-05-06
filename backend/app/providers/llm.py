"""LLM provider — Anthropic Claude.

Single async `generate(system, user)` function. The system prompt is built
in `app.generation.prompt`; this module is intentionally dumb about what
the prompt contains.
"""
from __future__ import annotations

from anthropic import AsyncAnthropic

from app.config import settings

_client: AsyncAnthropic | None = None

# Conservative cap; the grounded answers we ask for are short.
MAX_OUTPUT_TOKENS = 1024


def _get_client() -> AsyncAnthropic:
    global _client
    if _client is None:
        if not settings.anthropic_api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Add it to .env before asking."
            )
        _client = AsyncAnthropic(api_key=settings.anthropic_api_key)
    return _client


async def generate(system: str, user: str) -> str:
    client = _get_client()
    msg = await client.messages.create(
        model=settings.anthropic_model,
        max_tokens=MAX_OUTPUT_TOKENS,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    # Concatenate text blocks; tool-use blocks aren't expected here.
    return "".join(block.text for block in msg.content if block.type == "text").strip()
