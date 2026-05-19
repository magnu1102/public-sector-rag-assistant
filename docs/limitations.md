# Limitations

This is a portfolio project, kept deliberately small so the
ingestion → retrieval → grounded-answer → visible-sources flow stays
clean and readable. Below is the honest list of what it does **not** do
and what could come next.

## Current limitations

- **Text-native PDFs only.** Markdown is still the preferred source
  format. PDF support extracts ordinary page text via `pypdf`; it does
  not handle scanned/image-only PDFs, OCR, layout-rich tables, or sidecar
  metadata.
- **Pure vector retrieval.** No BM25 hybrid, no reranker. Quality on
  short queries against legal-style Norwegian text is best-effort.
- **Single embedding model.** `text-embedding-3-small` handles Norwegian
  reasonably but is not specialised for legal/government register.
- **`ivfflat` index, not HNSW.** Simpler to set up; fine for the
  hundreds-of-thousands-of-chunks scale this project targets. HNSW is a
  drop-in upgrade later.
- **No streaming.** `/ask` is a synchronous request/response. Acceptable
  for a portfolio demo; would be the obvious first UX upgrade.
- **No auth, no multi-tenancy, no rate limiting.** The system is meant
  to be run locally or behind a single trusted user.
- **No `/ingest` HTTP endpoint.** Ingestion is CLI-only, by design.
- **No multi-turn chat.** Each question is independent; no conversation
  history is sent to the model.
- **Small, hand-curated evaluation set.** Not a benchmark. Useful for
  catching regressions in retrieval and refusal, not for absolute
  quality claims.
- **Corpus is small and demo-sized.** Sample documents are excerpts, not
  full reproductions of source texts.

## Hallucination resistance — what's there, what isn't

**There:**
- System prompt requires answering only from numbered excerpts and using
  a fixed refusal phrase otherwise.
- Deterministic similarity-floor refusal (`MIN_SCORE`) short-circuits
  the LLM call when no chunk is a plausible match.
- Every answer is rendered alongside the exact source excerpts and
  similarity scores.

**Not there:**
- No automated faithfulness check (e.g. LLM-as-judge or NLI-based) —
  the eval harness verifies *citation presence* and *refusal*, not
  *factual entailment*.

## Realistic next steps (in roughly this order)

1. OCR/layout-rich PDF ingestion (`docling` or OCR for scanned files).
2. Hybrid retrieval — Postgres `tsvector` BM25 union with vector top-k.
3. Cross-encoder reranker on the union set.
4. Streaming `/ask` responses + a richer "Why this answer?" UI.
5. LLM-as-judge faithfulness scoring in the eval harness.
6. Filters in the API (`organization`, `doc_type`, `language`) and in
   the UI.
7. PDF citation-with-page-link in source cards.
