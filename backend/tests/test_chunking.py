"""Pure tests for chunking — no API, no DB."""
from __future__ import annotations

from app.ingestion.chunking import chunk_markdown, chunk_pdf_pages


def test_short_doc_yields_one_chunk_per_section() -> None:
    md = """# Title

Intro paragraph that is short.

## First section

Some body content here.

## Second section

More body content.
"""
    chunks = chunk_markdown(md)
    # Three sections (Title body, First section, Second section), all short.
    assert len(chunks) == 3
    assert chunks[0].section == "Title"
    assert chunks[1].section == "Title > First section"
    assert chunks[2].section == "Title > Second section"


def test_chunk_indices_are_sequential() -> None:
    md = "# A\n\nbody A\n\n# B\n\nbody B\n"
    chunks = chunk_markdown(md)
    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))


def test_content_hash_is_stable_and_distinct() -> None:
    md = "# A\n\nbody A\n\n# B\n\nbody B\n"
    chunks = chunk_markdown(md)
    hashes = [c.content_hash for c in chunks]
    assert len(set(hashes)) == len(hashes)  # all distinct
    # Re-running yields the same hashes — idempotency contract.
    again = chunk_markdown(md)
    assert [c.content_hash for c in again] == hashes


def test_long_section_is_windowed() -> None:
    big = " ".join(["lorem ipsum dolor sit amet"] * 1000)
    md = f"# Big section\n\n{big}\n"
    chunks = chunk_markdown(md, target_tokens=200, overlap_tokens=20)
    assert len(chunks) > 1
    assert all(c.section == "Big section" for c in chunks)


def test_empty_doc_yields_no_chunks() -> None:
    assert chunk_markdown("") == []
    assert chunk_markdown("   \n\n  ") == []


def test_pdf_page_chunking_preserves_page_metadata() -> None:
    chunks = chunk_pdf_pages([(2, "First page body."), (4, "Second page body.")])

    assert [c.chunk_index for c in chunks] == [0, 1]
    assert [c.section for c in chunks] == [None, None]
    assert [c.page for c in chunks] == [2, 4]
