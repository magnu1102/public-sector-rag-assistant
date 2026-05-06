"""Filesystem loader for Markdown documents with YAML front-matter.

Front-matter schema (all optional except title; falls back to filename):

    ---
    title: "..."
    source_url: "..."
    organization: "..."
    doc_type: "..."
    language: "no"
    ---
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import frontmatter


@dataclass(frozen=True)
class LoadedDocument:
    source_path: str
    title: str
    source_url: str | None
    organization: str | None
    doc_type: str | None
    language: str | None
    body: str


def _coerce_optional_str(value: object) -> str | None:
    if value is None:
        return None
    s = str(value).strip()
    return s or None


def load_markdown_file(path: Path) -> LoadedDocument:
    post = frontmatter.load(path)
    meta = post.metadata or {}
    title = _coerce_optional_str(meta.get("title")) or path.stem
    return LoadedDocument(
        source_path=str(path.resolve()),
        title=title,
        source_url=_coerce_optional_str(meta.get("source_url")),
        organization=_coerce_optional_str(meta.get("organization")),
        doc_type=_coerce_optional_str(meta.get("doc_type")),
        language=_coerce_optional_str(meta.get("language")),
        body=post.content,
    )


def iter_markdown_files(root: Path) -> list[Path]:
    """Return all `.md` files under `root` (recursively), sorted for stability."""
    if root.is_file() and root.suffix.lower() == ".md":
        return [root]
    return sorted(p for p in root.rglob("*.md") if p.is_file())
