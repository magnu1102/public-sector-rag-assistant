# Data sources

The MVP corpus is small, hand-picked, and Norwegian — drawn from open
public-sector publications. Sample Markdown documents live in
[`data/sample/`](../data/sample/) and are committed to the repo. Larger
or personal corpora, including text-native PDFs, go in `data/raw/`,
which is gitignored.

## Sample set (committed)

Each sample file is a Markdown document with a YAML front-matter block
that the ingestion pipeline reads as document metadata.

Front-matter schema:

```yaml
---
title: "Document title in Norwegian"
source_url: "https://www.regjeringen.no/..."
organization: "Regjeringen.no"     # publishing body
doc_type: "press_release"          # press_release | white_paper | guidance | law_excerpt
language: "no"                     # ISO 639-1
---
```

Current sample documents are short, paraphrased, or excerpted summaries
intended to demonstrate the pipeline. They are **not** full reproductions
of source texts — anyone wanting the authoritative version should follow
`source_url`.

## Why Norwegian public-sector content

- Multilingual realism — the embedding model has to handle Norwegian, and
  the prompt has to handle a Norwegian question against a Norwegian corpus
  rendered in an English UI. This is a realistic Nordic public-sector
  setup.
- Open, attributable sources — `regjeringen.no` and similar bodies publish
  under terms that allow excerpting with attribution.

## Adding your own documents

1. Drop Markdown or text-native PDF files into `data/raw/` (gitignored),
   or extend `data/sample/` with small redistributable Markdown samples.
2. For Markdown, add the YAML front-matter block above. For PDFs, the
   loader uses embedded PDF title/author metadata when available and
   otherwise falls back to the filename.
3. Run `python scripts/ingest.py data/raw` (or `data/sample`).
4. Re-running on the same files is a no-op — chunks are deduplicated by
   content hash.

## Attribution

Every committed sample includes a `source_url` in its front-matter. The
frontend renders this link on each source card so a reader can always
verify the original.
