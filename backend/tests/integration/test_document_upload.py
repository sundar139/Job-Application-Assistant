from pathlib import Path

import fitz
from docx import Document as DocxDocument


def _create_pdf(path: Path) -> None:
    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "Rohan Test Resume\nPython FastAPI SQLite")
    pdf.save(path)
    pdf.close()


def _create_docx(path: Path) -> None:
    doc = DocxDocument()
    doc.add_paragraph("Source grounded generation")
    doc.add_paragraph("Project Alpha uses retrieval augmented generation")
    doc.save(path)


def _create_chat(client) -> str:
    response = client.post("/api/chats", json={"company_name": "Gamma"})
    assert response.status_code == 201
    return response.json()["id"]


def _upload_file(client, chat_id: str, path: Path, name: str, content_type: str):
    with path.open("rb") as f:
        files = {"file": (name, f, content_type)}
        return client.post(
            f"/api/chats/{chat_id}/documents",
            files=files,
            data={"document_kind": "resume"},
        )


def test_upload_pdf(client, tmp_path: Path):
    chat_id = _create_chat(client)
    pdf_path = tmp_path / "sample.pdf"
    _create_pdf(pdf_path)

    response = _upload_file(client, chat_id, pdf_path, "sample.pdf", "application/pdf")
    assert response.status_code == 201
    body = response.json()
    assert body["original_filename"] == "sample.pdf"
    assert "Rohan Test Resume" in body["text_preview"]
    assert Path(body["storage_path"]).exists()


def test_upload_docx(client, tmp_path: Path):
    chat_id = _create_chat(client)
    docx_path = tmp_path / "sample.docx"
    _create_docx(docx_path)

    response = _upload_file(
        client,
        chat_id,
        docx_path,
        "sample.docx",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    assert response.status_code == 201
    body = response.json()
    assert body["original_filename"] == "sample.docx"
    assert "Source grounded generation" in body["text_preview"]
    assert Path(body["storage_path"]).exists()


def test_upload_markdown(client, tmp_path: Path):
    chat_id = _create_chat(client)
    md_path = tmp_path / "sample.md"
    md_path.write_text("Project Alpha uses retrieval augmented generation", encoding="utf-8")

    response = _upload_file(client, chat_id, md_path, "sample.md", "text/markdown")
    assert response.status_code == 201
    body = response.json()
    assert body["original_filename"] == "sample.md"
    assert "retrieval augmented generation" in body["text_preview"]
    assert Path(body["storage_path"]).exists()


def test_upload_filename_with_ampersand(client, tmp_path: Path):
    chat_id = _create_chat(client)
    md_path = tmp_path / "Resume & Profile.md"
    md_path.write_text("Rohan Test Resume", encoding="utf-8")

    response = _upload_file(client, chat_id, md_path, "Resume & Profile.md", "text/markdown")
    assert response.status_code == 201
    body = response.json()
    assert body["original_filename"] == "Resume & Profile.md"
    assert body["stored_filename"] != "Resume & Profile.md"
