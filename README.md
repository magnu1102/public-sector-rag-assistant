# public-sector-rag-assistant

A source-grounded RAG (retrieval-augmented generation) assistant for open
Norwegian public-sector documents, with a strong emphasis on
**traceability**, **visible citations**, and **responsible refusal** when
the corpus does not support an answer.

> **Project status — portfolio MVP, not production.** The Compose stack
> uses dev-only defaults: hardcoded local Postgres credentials
> (`rag/rag`), `uvicorn --reload`, no AuthN/AuthZ on `/ask`, no rate
> limiting, and unpinned dependency minimums. Run it locally; do not
> expose it to the internet as-is. See [docs/limitations.md](docs/limitations.md)
> for the full list of what's intentionally out of scope.

## What it does

- Ingests open Norwegian public-sector Markdown and text-native PDF
  documents into a pgvector index (heading/page-aware chunking,
  idempotent by chunk hash).
- Retrieves the top-k most relevant chunks for a user question via cosine
  similarity.
- Generates an answer **grounded only in the retrieved excerpts**, with
  numbered `[n]` citations enforced by a strict system prompt.
- Surfaces every retrieved chunk and its similarity score in the UI so the
  user can verify each claim.
- Refuses with *"I don't have enough source support to answer that."*
  when (a) top-1 similarity is below `MIN_SCORE`, or (b) the LLM judges
  the excerpts insufficient — instead of inventing an answer.

## Stack

| Layer        | Choice                                                        |
| ------------ | ------------------------------------------------------------- |
| Backend      | Python 3.12, FastAPI, SQLAlchemy 2.0 async, Alembic           |
| Vector store | PostgreSQL 16 + pgvector (ivfflat, cosine)                    |
| LLM          | Anthropic Claude (default `claude-haiku-4-5`)                 |
| Embeddings   | OpenAI `text-embedding-3-small` (1536 dims)                   |
| Frontend     | React + TypeScript + Vite + Tailwind                          |
| Orchestration| Docker Compose (Postgres + backend); frontend runs locally    |

## Repository layout

```
backend/    FastAPI app, ingestion pipeline, retrieval, generation
frontend/   Vite + React + TS UI (Ask page, Documents page)
data/
  sample/   Small, safely-redistributable Markdown samples (committed)
  raw/      Larger / personal corpora (gitignored)
docs/       Architecture, RAG design, data sources, evaluation, limitations
scripts/    ingest.py, reset_db.py, run_eval.py
eval/       Hand-curated evaluation set + gitignored result snapshots
```

## Local setup

```bash
cp .env.example .env            # then fill in ANTHROPIC_API_KEY and OPENAI_API_KEY
docker compose up -d            # postgres + backend (runs alembic on startup)
docker compose exec backend python /scripts/ingest.py /data/sample
cd frontend && npm install && npm run dev
```

The backend listens on `http://localhost:8000`; the Vite dev server on
`http://localhost:5173`.

`scripts/ingest.py` accepts a directory, a single `.md` file, or a
single text-native `.pdf` file. Scanned/image-only PDFs are intentionally
out of scope unless OCR is added later.

### Useful commands

```bash
# Run the eval harness against the live backend
docker compose exec backend python /scripts/run_eval.py

# Wipe and re-ingest (destructive — local DB only)
docker compose exec backend python /scripts/reset_db.py --yes
docker compose exec backend alembic -c alembic.ini upgrade head
docker compose exec backend python /scripts/ingest.py /data/sample

# Backend tests
cd backend && uv run pytest
```

## Documentation

- [Architecture](docs/architecture.md) — components, flow, what's out of scope
- [RAG design](docs/rag-design.md) — chunking, retrieval, prompt, refusal logic
- [Data sources](docs/data-sources.md) — what's in `data/sample/` and why
- [Evaluation](docs/evaluation.md) — harness, metrics, baseline results
- [Limitations](docs/limitations.md) — the honest list

## License

MIT — see [LICENSE](LICENSE).
