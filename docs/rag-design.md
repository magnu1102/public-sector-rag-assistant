# RAG design

This document describes the concrete design choices for chunking, retrieval,
prompt construction, and the refusal policy that prevents the model from
inventing facts.

## Chunking

- **Input format:** Markdown with optional YAML front-matter for metadata
  (`title`, `source_url`, `organization`, `doc_type`, `language`), plus
  text-native PDFs via `pypdf`.
- **Strategy:** heading-aware splitting first (`#`, `##`, `###`), then a
  sliding window of ~800 tokens with ~100 tokens of overlap inside each
  section that exceeds the window. Small sections stay whole.
- **Per-chunk metadata:** `document_id`, `chunk_index`, optional
  `section` (nearest Markdown heading path), optional `page` for PDFs,
  `content_hash` (SHA-256 of content; used as the idempotency key on
  re-ingest).
- **Why heading-aware first:** preserves semantic boundaries — a chunk
  almost always represents a coherent section of a document, which improves
  both retrieval relevance and the readability of the source cards in the
  UI.
- **PDF handling:** extracted PDF text is chunked page-by-page so source
  cards can display page metadata. Scanned/image-only PDFs are skipped
  unless OCR is added later.

## Retrieval

- **Embedding model:** OpenAI `text-embedding-3-small` (1536 dims). Handles
  Norwegian and English in the same vector space, which matters for our
  bilingual corpus.
- **Index:** pgvector `ivfflat` with `vector_cosine_ops`.
- **Query:** embed the user's question, run cosine top-k (default `TOP_K=5`).
- **Returned shape:** for each chunk: similarity score, chunk text,
  document title, organization, source URL, section, and page when known.
- **Filters (later):** the schema is set up to support filtering by
  `organization` or `doc_type`. Not exposed in the MVP API.

## Generation

The prompt has three parts:

1. **System instructions** that pin the model to the supplied excerpts:
   - Answer **only** using the numbered excerpts below.
   - Cite each claim with `[n]` matching the excerpt number.
   - If the excerpts do not contain enough information to answer, reply
     with the exact string: `I don't have enough source support to answer
     that.` and nothing else.
   - Do not invent document names, dates, legal requirements, or
     recommendations.
2. **The numbered excerpts**, each prefixed with `[n]` and a short header
   like `[1] (Tittel — regjeringen.no, section: …)`.
3. **The user question.**

## Refusal policy — two layers

The model can still hallucinate even with good prompting. We add a
**deterministic guard** in front of the LLM call:

1. **Similarity floor.** If the top-1 retrieved chunk has a cosine
   similarity below `MIN_SCORE` (default `0.25`), `answerer.py` returns
   the canonical refusal response **without calling the LLM at all**.
   The retrieved (low-scoring) chunks are still returned to the client so
   the user can see why the system refused.
2. **Prompt-level instruction.** The system prompt requires the same
   refusal phrase when excerpts are present but don't actually cover the
   question.

The fixed refusal string is defined once in `backend/app/generation/prompt.py`
and reused by the eval harness so that "did the system refuse?" is a simple
string check.

## Citations

- The model emits `[n]` markers inline with claims.
- `answerer.py` parses those markers and returns a `citations: number[]`
  list alongside the answer text and the full retrieved-chunk set.
- The frontend renders `[n]` as a clickable link that scrolls to and
  highlights the matching source card.

## What this design *does not* do (yet)

- No reranker (cross-encoder or LLM-as-reranker).
- No hybrid BM25 + vector search — pure vector retrieval.
- No query rewriting / HyDE.
- No multi-hop reasoning.

These are realistic next steps, listed in [limitations.md](limitations.md).
