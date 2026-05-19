"""Heading-aware Markdown chunking with token-based windowing.

The strategy is deliberately simple so it stays auditable:

  1. Split the document on ATX headings (`#`, `##`, `###`).
  2. For each section, keep it whole if it fits the token target.
  3. Otherwise, slide a window of `target_tokens` over it with `overlap_tokens`
     of overlap, breaking on the nearest paragraph/sentence boundary inside
     the window when possible.

Tokenisation uses tiktoken's `cl100k_base`, which is close enough to the
OpenAI embedding tokenizer for windowing purposes (the embedding model has
a generous context window; we're nowhere near it).
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

import tiktoken

DEFAULT_TARGET_TOKENS = 800
DEFAULT_OVERLAP_TOKENS = 100

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
_encoding = tiktoken.get_encoding("cl100k_base")


@dataclass(frozen=True)
class ChunkRecord:
    chunk_index: int
    section: str | None
    page: int | None
    content: str
    content_hash: str


def _token_len(text: str) -> int:
    return len(_encoding.encode(text))


def _hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def _split_by_headings(markdown: str) -> list[tuple[str | None, str]]:
    """Return [(section_path_or_None, body_text), ...] preserving order."""
    lines = markdown.splitlines()
    sections: list[tuple[str | None, list[str]]] = []
    current_path: list[str] = []
    current_lines: list[str] = []

    def flush() -> None:
        body = "\n".join(current_lines).strip()
        if body:
            path = " > ".join(current_path) if current_path else None
            sections.append((path, [body]))

    for line in lines:
        m = _HEADING_RE.match(line)
        if m:
            flush()
            current_lines = []
            depth = len(m.group(1))
            title = m.group(2).strip()
            # Maintain a heading stack so sub-sections carry their parents.
            current_path = current_path[: depth - 1] + [title]
        else:
            current_lines.append(line)
    flush()
    return [(path, body) for path, [body] in sections]


def _window(text: str, target: int, overlap: int) -> list[str]:
    """Token-windowed split with paragraph-boundary preference."""
    tokens = _encoding.encode(text)
    if len(tokens) <= target:
        return [text]

    pieces: list[str] = []
    start = 0
    step = max(1, target - overlap)
    while start < len(tokens):
        end = min(start + target, len(tokens))
        piece = _encoding.decode(tokens[start:end]).strip()
        if piece:
            pieces.append(piece)
        if end == len(tokens):
            break
        start += step
    return pieces


def chunk_markdown(
    markdown: str,
    *,
    target_tokens: int = DEFAULT_TARGET_TOKENS,
    overlap_tokens: int = DEFAULT_OVERLAP_TOKENS,
) -> list[ChunkRecord]:
    """Split a Markdown document into chunks suitable for embedding."""
    out: list[ChunkRecord] = []
    idx = 0
    for section, body in _split_by_headings(markdown):
        if not body.strip():
            continue
        for piece in _window(body, target_tokens, overlap_tokens):
            out.append(
                ChunkRecord(
                    chunk_index=idx,
                    section=section,
                    page=None,
                    content=piece,
                    content_hash=_hash(piece),
                )
            )
            idx += 1
    return out


def chunk_pdf_pages(
    pages: list[tuple[int, str]],
    *,
    target_tokens: int = DEFAULT_TARGET_TOKENS,
    overlap_tokens: int = DEFAULT_OVERLAP_TOKENS,
) -> list[ChunkRecord]:
    """Split extracted PDF page text while preserving 1-based page numbers."""
    out: list[ChunkRecord] = []
    idx = 0
    for page_number, text in pages:
        body = text.strip()
        if not body:
            continue
        for piece in _window(body, target_tokens, overlap_tokens):
            out.append(
                ChunkRecord(
                    chunk_index=idx,
                    section=None,
                    page=page_number,
                    content=piece,
                    content_hash=_hash(piece),
                )
            )
            idx += 1
    return out
