"""List indexed documents with chunk counts."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Chunk, Document
from app.schemas import DocumentOut

router = APIRouter(tags=["documents"])


@router.get("/documents", response_model=list[DocumentOut])
async def list_documents(
    session: AsyncSession = Depends(get_session),
) -> list[DocumentOut]:
    chunk_count = func.count(Chunk.id).label("chunk_count")
    stmt = (
        select(Document, chunk_count)
        .outerjoin(Chunk, Chunk.document_id == Document.id)
        .group_by(Document.id)
        .order_by(Document.created_at.desc())
    )
    rows = (await session.execute(stmt)).all()
    return [
        DocumentOut(
            id=doc.id,
            title=doc.title,
            source_url=doc.source_url,
            organization=doc.organization,
            doc_type=doc.doc_type,
            language=doc.language,
            chunk_count=count,
            created_at=doc.created_at,
        )
        for doc, count in rows
    ]
