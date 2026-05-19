"""Pydantic schemas for the public API."""
from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class DocumentOut(BaseModel):
    id: uuid.UUID
    title: str
    source_url: str | None = None
    organization: str | None = None
    doc_type: str | None = None
    language: str | None = None
    chunk_count: int
    created_at: datetime


class RetrievedChunk(BaseModel):
    """One chunk surfaced by retrieval, exposed verbatim to the client."""

    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_title: str
    organization: str | None = None
    source_url: str | None = None
    section: str | None = None
    page: int | None = None
    chunk_index: int
    score: float = Field(..., description="Cosine similarity in [0, 1].")
    content: str


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)


class AskResponse(BaseModel):
    answer: str
    refused: bool = Field(
        ...,
        description=(
            "True when the system declined to answer. Either the similarity "
            "floor was not met, or the LLM emitted the refusal phrase."
        ),
    )
    citations: list[int] = Field(
        default_factory=list,
        description="Excerpt numbers cited inline in `answer` (parsed from [n] markers).",
    )
    sources: list[RetrievedChunk] = Field(
        default_factory=list,
        description="All retrieved chunks, in the order shown to the LLM.",
    )
