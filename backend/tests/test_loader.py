"""Tests for filesystem document loading."""
from __future__ import annotations

from pathlib import Path

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from app.ingestion.loader import iter_document_files, load_file, load_pdf_file


def _write_text_pdf(path: Path, text: str) -> None:
    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)

    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})}
    )

    stream = DecodedStreamObject()
    stream.set_data(f"BT /F1 12 Tf 72 240 Td ({text}) Tj ET".encode())
    page[NameObject("/Contents")] = writer._add_object(stream)
    writer.add_metadata({"/Title": "PDF Title", "/Author": "PDF Agency"})

    with path.open("wb") as f:
        writer.write(f)


def test_iter_document_files_includes_markdown_and_pdf(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("# A\n\nbody", encoding="utf-8")
    (tmp_path / "b.pdf").write_bytes(b"%PDF-1.4\n")
    (tmp_path / "ignored.txt").write_text("skip", encoding="utf-8")

    assert [p.name for p in iter_document_files(tmp_path)] == ["a.md", "b.pdf"]


def test_load_file_routes_markdown(tmp_path: Path) -> None:
    path = tmp_path / "doc.md"
    path.write_text('---\ntitle: "Markdown title"\n---\n\n# Body\n', encoding="utf-8")

    doc = load_file(path)

    assert doc.title == "Markdown title"
    assert doc.body.strip() == "# Body"
    assert doc.pages == []


def test_load_pdf_file_extracts_text_and_metadata(tmp_path: Path) -> None:
    path = tmp_path / "doc.pdf"
    _write_text_pdf(path, "Hello PDF ingestion")

    doc = load_pdf_file(path)

    assert doc.title == "PDF Title"
    assert doc.organization == "PDF Agency"
    assert doc.doc_type == "pdf"
    assert doc.pages == [(1, "Hello PDF ingestion")]
