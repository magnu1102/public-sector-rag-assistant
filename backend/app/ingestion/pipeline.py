"""End-to-end ingestion: load -> chunk -> embed -> upsert.

Idempotency:
- Documents are keyed on `source_path`. Re-ingesting a file replaces its
  chunks (delete + insert) so edits to the source file flow through.
- Chunks are keyed on `content_hash`. If a re-ingest produces a chunk
  that already exists (e.g. same text with different doc), it is skipped.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import SessionLocal
from app.ingestion.chunking import chunk_markdown, chunk_pdf_pages
from app.ingestion.loader import LoadedDocument, iter_document_files, load_file
from app.models import Chunk, Document
from app.providers.embeddings import embed_texts

log = logging.getLogger(__name__)


@dataclass
class IngestStats:
    documents_processed: int = 0
    documents_skipped: int = 0
    chunks_created: int = 0
    chunks_skipped_existing: int = 0


async def _upsert_document(session: AsyncSession, doc: LoadedDocument) -> Document:
    existing = await session.scalar(
        select(Document).where(Document.source_path == doc.source_path)
    )
    if existing is None:
        record = Document(
            title=doc.title,
            source_url=doc.source_url,
            organization=doc.organization,
            doc_type=doc.doc_type,
            language=doc.language,
            source_path=doc.source_path,
        )
        session.add(record)
        await session.flush()  # populate record.id
        return record

    # Document already exists — refresh metadata and clear old chunks.
    existing.title = doc.title
    existing.source_url = doc.source_url
    existing.organization = doc.organization
    existing.doc_type = doc.doc_type
    existing.language = doc.language
    await session.execute(delete(Chunk).where(Chunk.document_id == existing.id))
    await session.flush()
    return existing


async def ingest_file(session: AsyncSession, path: Path, stats: IngestStats) -> None:
    doc = load_file(path)
    chunks = chunk_pdf_pages(doc.pages) if doc.pages else chunk_markdown(doc.body)
    if not chunks:
        log.warning("No chunks produced for %s — skipping", path)
        stats.documents_skipped += 1
        return

    record = await _upsert_document(session, doc)

    # Embed in one batch per file. For larger corpora, batch across files.
    embeddings = await embed_texts([c.content for c in chunks])

    # Skip chunks whose hash already exists (handles cross-document duplicates).
    existing_hashes = set(
        (
            await session.scalars(
                select(Chunk.content_hash).where(
                    Chunk.content_hash.in_([c.content_hash for c in chunks])
                )
            )
        ).all()
    )

    new_chunks = 0
    for c, vec in zip(chunks, embeddings, strict=True):
        if c.content_hash in existing_hashes:
            stats.chunks_skipped_existing += 1
            continue
        session.add(
            Chunk(
                document_id=record.id,
                chunk_index=c.chunk_index,
                section=c.section,
                page=c.page,
                content=c.content,
                content_hash=c.content_hash,
                embedding=vec,
            )
        )
        existing_hashes.add(c.content_hash)
        new_chunks += 1
    stats.chunks_created += new_chunks
    stats.documents_processed += 1
    log.info(
        "Ingested %s — %d chunks (%d new)",
        path.name,
        len(chunks),
        new_chunks,
    )


async def ingest_dir(root: Path) -> IngestStats:
    files = iter_document_files(root)
    stats = IngestStats()
    if not files:
        log.warning("No Markdown or PDF files found under %s", root)
        return stats
    async with SessionLocal() as session:
        for path in files:
            await ingest_file(session, path, stats)
        await session.commit()
    return stats
