# public-sector-rag-assistant

A source-grounded RAG (retrieval-augmented generation) assistant for open
public-sector documents, with a strong emphasis on **traceability**, **visible
citations**, and **responsible refusal** when the corpus does not support an
answer.

> **Status:** scaffolding — Phase 0. End-to-end MVP and full README land in
> later phases (see [docs/architecture.md](docs/architecture.md) and the
> implementation plan).

## What it will do

- Ingest open Norwegian public-sector documents (Markdown first, PDF later).
- Retrieve the most relevant chunks for a user question via pgvector.
- Generate an answer **grounded only in the retrieved excerpts**, with
  numbered citations.
- Show the source excerpts and similarity scores so the user can verify
  every claim.
- Clearly say *"I don't have enough source support to answer that"* when the
  excerpts don't cover the question — instead of inventing an answer.

## Stack

| Layer        | Choice                                                        |
| ------------ | ------------------------------------------------------------- |
| Backend      | Python 3.12, FastAPI, SQLAlchemy 2.0 async, Alembic           |
| Vector store | PostgreSQL 16 + pgvector                                      |
| LLM          | Anthropic Claude (default `claude-haiku-4-5`)                 |
| Embeddings   | OpenAI `text-embedding-3-small` (1536 dims)                   |
| Frontend     | React + TypeScript + Vite + Tailwind                          |
| Orchestration| Docker Compose (Postgres + backend); frontend runs locally    |
| Tooling      | `uv` for Python dependency management                         |

## Repository layout

```
backend/    FastAPI app, ingestion pipeline, retrieval, generation
frontend/   Vite + React + TS UI (Ask page, Documents page)
data/
  sample/   Small, safely-redistributable sample documents (committed)
  raw/      Larger / personal corpora (gitignored)
docs/       Architecture, RAG design, data sources, evaluation, limitations
scripts/    ingest.py, reset_db.py, run_eval.py
eval/       Hand-curated evaluation set
```

## Local setup (target — wired up in Phase 2)

```bash
cp .env.example .env            # then fill in ANTHROPIC_API_KEY and OPENAI_API_KEY
docker compose up -d            # postgres + backend
docker compose exec backend python scripts/ingest.py data/sample
cd frontend && npm install && npm run dev
```

## Documentation

- [Architecture](docs/architecture.md)
- [RAG design](docs/rag-design.md)
- [Data sources](docs/data-sources.md)
- [Evaluation](docs/evaluation.md)
- [Limitations](docs/limitations.md)

## License

TBD — placeholder until first public release.
