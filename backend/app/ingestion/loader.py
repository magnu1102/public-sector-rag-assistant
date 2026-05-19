"""Filesystem loaders for Markdown and text-native PDF documents.

Markdown front-matter schema (all optional except title; falls back to filename):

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
from pypdf import PdfReader


@dataclass(frozen=True)
class LoadedDocument:
    source_path: str
    title: str
    source_url: str | None
    organization: str | None
    doc_type: str | None
    language: str | None
    body: str
    pages: list[tuple[int, str]]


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
        pages=[],
    )


def _metadata_value(metadata: object, attr: str) -> str | None:
    return _coerce_optional_str(getattr(metadata, attr, None))


def load_pdf_file(path: Path) -> LoadedDocument:
    reader = PdfReader(path)
    metadata = reader.metadata
    pages = [
        (idx, text)
        for idx, page in enumerate(reader.pages, start=1)
        if (text := (page.extract_text() or "").strip())
    ]
    return LoadedDocument(
        source_path=str(path.resolve()),
        title=_metadata_value(metadata, "title") or path.stem,
        source_url=None,
        organization=_metadata_value(metadata, "author"),
        doc_type="pdf",
        language=None,
        body="",
        pages=pages,
    )


def load_file(path: Path) -> LoadedDocument:
    suffix = path.suffix.lower()
    if suffix == ".md":
        return load_markdown_file(path)
    if suffix == ".pdf":
        return load_pdf_file(path)
    raise ValueError(f"unsupported file type: {path}")


def iter_document_files(root: Path) -> list[Path]:
    """Return ingestable files under `root` (recursively), sorted for stability."""
    supported = {".md", ".pdf"}
    if root.is_file() and root.suffix.lower() in supported:
        return [root]
    return sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in supported)
