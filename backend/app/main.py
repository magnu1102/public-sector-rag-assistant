"""FastAPI app entrypoint."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import ask, documents, health

app = FastAPI(
    title="public-sector-rag-assistant",
    version="0.1.0",
    description="Source-grounded RAG over public-sector documents.",
)

# Vite dev server on 5173 is the only expected origin in MVP.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(documents.router)
app.include_router(ask.router)
