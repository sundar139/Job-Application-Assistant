from pathlib import Path

import fitz
import pytest
from docx import Document as DocxDocument

from app.services.text_extraction import UnsupportedDocumentTypeError, extract_text

TEXT_LINES = [
    "Rohan Test Resume",
    "Python FastAPI SQLite",
    "Source grounded generation",
    "Project Alpha uses retrieval augmented generation",
]


def _create_pdf(path: Path) -> None:
    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "\n".join(TEXT_LINES))
    pdf.save(path)
    pdf.close()


def _create_docx(path: Path) -> None:
    doc = DocxDocument()
    for line in TEXT_LINES:
        doc.add_paragraph(line)
    doc.save(path)


def test_pdf_extraction(tmp_path: Path) -> None:
    pdf_path = tmp_path / "sample.pdf"
    _create_pdf(pdf_path)

    extracted = extract_text(pdf_path)
    assert "Rohan Test Resume" in extracted
    assert "Python FastAPI SQLite" in extracted


def test_docx_extraction(tmp_path: Path) -> None:
    docx_path = tmp_path / "sample.docx"
    _create_docx(docx_path)

    extracted = extract_text(docx_path)
    assert "Source grounded generation" in extracted


def test_markdown_extraction(tmp_path: Path) -> None:
    md_path = tmp_path / "sample.md"
    md_path.write_text("\n".join(TEXT_LINES), encoding="utf-8")

    extracted = extract_text(md_path)
    assert "Project Alpha uses retrieval augmented generation" in extracted


def test_unsupported_type_raises(tmp_path: Path) -> None:
    bad_path = tmp_path / "sample.csv"
    bad_path.write_text("a,b", encoding="utf-8")

    with pytest.raises(UnsupportedDocumentTypeError, match="Unsupported file type"):
        extract_text(bad_path)
