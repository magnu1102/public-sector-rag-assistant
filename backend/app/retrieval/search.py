"""Vector retrieval over `chunks` using pgvector cosine distance."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Chunk, Document
from app.schemas import RetrievedChunk


async def search(
    session: AsyncSession,
    query_embedding: list[float],
    *,
    top_k: int,
) -> list[RetrievedChunk]:
    """Return the top-k chunks by cosine similarity, joined with document metadata.

    pgvector's `<=>` operator is cosine *distance* in [0, 2]. We expose
    similarity in [0, 1] = 1 - distance/2 to keep the API friendly.
    """
    distance = Chunk.embedding.cosine_distance(query_embedding)
    stmt = (
        select(
            Chunk.id,
            Chunk.document_id,
            Chunk.chunk_index,
            Chunk.section,
            Chunk.page,
            Chunk.content,
            Document.title,
            Document.organization,
            Document.source_url,
            distance.label("distance"),
        )
        .join(Document, Document.id == Chunk.document_id)
        .order_by(distance.asc())
        .limit(top_k)
    )
    rows = (await session.execute(stmt)).all()
    return [
        RetrievedChunk(
            chunk_id=row.id,
            document_id=row.document_id,
            document_title=row.title,
            organization=row.organization,
            source_url=row.source_url,
            section=row.section,
            page=row.page,
            chunk_index=row.chunk_index,
            score=max(0.0, 1.0 - float(row.distance) / 2.0),
            content=row.content,
        )
        for row in rows
    ]
