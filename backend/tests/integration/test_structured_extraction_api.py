from pathlib import Path

from sqlalchemy import select

from app.db import models
from app.services.ollama_client import OllamaClient

FIXTURES_ROOT = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures"


def _create_chat(client) -> str:
    response = client.post("/api/chats", json={"company_name": "Pond & Company"})
    assert response.status_code == 201
    return response.json()["id"]


def _upload_markdown_document(client, chat_id: str, fixture_name: str, kind: str) -> str:
    path = FIXTURES_ROOT / fixture_name
    with path.open("rb") as fh:
        response = client.post(
            f"/api/chats/{chat_id}/documents",
            files={"file": (fixture_name, fh, "text/markdown")},
            data={"document_kind": kind},
        )
    assert response.status_code == 201
    return response.json()["id"]


def test_extract_jd_from_document_id(client):
    chat_id = _create_chat(client)
    jd_document_id = _upload_markdown_document(
        client, chat_id, "sample_pond_company_jd.md", "job_description"
    )

    response = client.post("/api/extraction/jd", json={"document_id": jd_document_id})
    assert response.status_code == 200

    body = response.json()
    assert body["company_name"] == "Pond & Company"
    assert body["job_title"] == "AI Engineer"
    assert "Georgia" in (body["location"] or "")
    assert body["evidence"]


def test_combined_extraction_run_persists_output(client, db_session):
    chat_id = _create_chat(client)
    jd_document_id = _upload_markdown_document(
        client, chat_id, "sample_pond_company_jd.md", "job_description"
    )
    resume_document_id = _upload_markdown_document(
        client,
        chat_id,
        "sample_resume_profile.md",
        "resume",
    )
    projects_document_id = _upload_markdown_document(
        client,
        chat_id,
        "sample_projects.md",
        "projects",
    )
    experience_document_id = _upload_markdown_document(
        client, chat_id, "sample_experience.md", "experience"
    )

    response = client.post(
        f"/api/chats/{chat_id}/extraction/run",
        json={
            "job_description_document_id": jd_document_id,
            "resume_document_id": resume_document_id,
            "projects_document_id": projects_document_id,
            "experience_document_id": experience_document_id,
        },
    )
    assert response.status_code == 200

    body = response.json()
    assert body["job_description"]["company_name"] == "Pond & Company"
    assert len(body["projects"]) >= 5
    assert len(body["experience"]) == 3

    rows = list(
        db_session.scalars(
            select(models.StructuredExtraction).where(
                models.StructuredExtraction.chat_id == chat_id
            )
        )
    )
    assert len(rows) >= 4


def test_invalid_document_id_returns_clean_404(client):
    response = client.post("/api/extraction/jd", json={"document_id": "does-not-exist"})
    assert response.status_code == 404


def test_empty_extraction_input_fails_cleanly(client):
    response = client.post("/api/extraction/jd", json={})
    assert response.status_code == 400
    assert "text or document_id" in response.json()["detail"]


def test_unknown_document_kind_fails_cleanly(client):
    chat_id = _create_chat(client)
    response = client.post(
        f"/api/chats/{chat_id}/extraction/run",
        json={"unknown_document_id": "abc"},
    )
    assert response.status_code == 422


def test_extraction_does_not_require_live_ollama(client, monkeypatch):
    def _fail_generate(*args, **kwargs):  # type: ignore[no-untyped-def]
        raise RuntimeError("live ollama should not be called for deterministic extraction")

    monkeypatch.setattr(OllamaClient, "generate", _fail_generate)
    source = (FIXTURES_ROOT / "sample_pond_company_jd.md").read_text(encoding="utf-8")

    response = client.post("/api/extraction/jd", json={"text": source})
    assert response.status_code == 200
    assert response.json()["company_name"] == "Pond & Company"
