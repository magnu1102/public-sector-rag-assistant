# Architecture

## Goal

A small, readable RAG system that answers questions about open public-sector
documents and shows the user **exactly** which source excerpts the answer
came from. Hallucination resistance — via visible sources, citation
requirements, and a similarity-floor refusal — is a first-class concern, not
an afterthought.

## High-level flow

```
                  ┌──────────────┐
                  │  data/sample │  Markdown + YAML front-matter
                  └──────┬───────┘
                         │
                  scripts/ingest.py
                         │
        ┌────────────────┴────────────────┐
        │ 1. Load MD front-matter or PDF  │
        │    metadata/page text           │
        │ 2. Chunk (heading/page-aware)   │
        │ 3. Embed (OpenAI)               │
        │ 4. Upsert (idempotent by hash)  │
        └────────────────┬────────────────┘
                         ▼
                ┌──────────────────┐
                │ Postgres+pgvector│
                └────────┬─────────┘
                         │
                         │ POST /ask { question }
                         ▼
              ┌────────────────────────┐
              │  retrieval/search.py   │  embed q, cosine top-k
              └──────────┬─────────────┘
                         │
                         ▼
              ┌────────────────────────┐
              │ generation/answerer.py │  enforce MIN_SCORE,
              │                        │  build grounded prompt,
              │                        │  call Anthropic
              └──────────┬─────────────┘
                         │
                         ▼
                  AskResponse
                  (answer, citations, sources)
                         │
                         ▼
                ┌──────────────────┐
                │ React + Vite UI  │  shows answer, [n]→source,
                │                  │  scores, debug panel
                └──────────────────┘
```

## Components

- **Backend (FastAPI)** — `/health`, `/documents`, `/ask`. Async SQLAlchemy
  sessions; pgvector for similarity search; thin Anthropic + OpenAI client
  modules in `app/providers/`.
- **Database (pgvector)** — `documents` and `chunks` tables. `chunks.embedding
  vector(1536)`; ivfflat cosine index.
- **Ingestion (CLI)** — `scripts/ingest.py` walks a directory, calls
  `app.ingestion.pipeline.ingest_dir()`, and supports `.md` plus
  text-native `.pdf` files. Idempotent via SHA-256 of chunk content.
- **Frontend (Vite + React + TS)** — Ask page and Documents page. Citations
  in the answer link to the corresponding source card.

## Why these choices

- **pgvector over a dedicated vector DB** — one less moving part for a
  portfolio project; transactional consistency between metadata and
  embeddings; SQL filters available "for free" later.
- **Anthropic for generation, OpenAI for embeddings** — best-of-class on
  each axis. Each is a one-file swap thanks to the `app/providers/` split.
- **No provider abstraction layer (yet)** — two thin modules with
  function-level APIs. We add a `Protocol`/ABC the day we add a second
  provider, not before.
- **CLI-only ingestion** — keeps the HTTP surface minimal and avoids the
  auth/permissions detour an `/ingest` endpoint would force.

## What is intentionally **out of scope** for the MVP

- AuthN/AuthZ, multi-tenancy, rate limiting.
- Streaming responses.
- Scanned/OCR PDF, DOCX, and HTML ingestion.
- Reranking, hybrid BM25+vector search.
- Agentic tool use, multi-turn chat history.

See [limitations.md](limitations.md) for the honest list.
