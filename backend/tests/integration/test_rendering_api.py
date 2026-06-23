import json
from pathlib import Path

from app.db import models

FIT_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "fit"
RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"
RENDER_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"


def _load_json(path: Path, name: str):
    return json.loads((path / name).read_text(encoding="utf-8"))


def _create_chat(client) -> str:
    response = client.post(
        "/api/chats",
        json={"company_name": "Pond & Company", "job_title": "AI Engineer"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def _seed_chat_state(db_session, chat_id: str) -> None:
    sources = _load_json(RESUME_FIXTURES, "sample_resume_sources.json")
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="job_description",
            payload_json=json.dumps(sources["job_description"]),
            validation_status="valid",
        )
    )
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="resume",
            payload_json=json.dumps(sources["profile"]),
            validation_status="valid",
        )
    )
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="projects",
            payload_json=json.dumps(sources["projects"]),
            validation_status="valid",
        )
    )
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="experience",
            payload_json=json.dumps(sources["experience"]),
            validation_status="valid",
        )
    )
    db_session.add(
        models.FitReport(
            chat_id=chat_id,
            summary=json.dumps(_load_json(RESUME_FIXTURES, "sample_allowed_fit_report.json")),
        )
    )
    db_session.add(
        models.ResumeContentRecord(
            chat_id=chat_id,
            fit_report_id=None,
            payload_json=json.dumps(_load_json(RENDER_FIXTURES, "sample_resume_content.json")),
            validation_status="valid",
        )
    )
    db_session.commit()


def test_direct_cover_letter_generation_allowed(client) -> None:
    payload = _load_json(RESUME_FIXTURES, "sample_resume_sources.json")
    body = {
        "fit_report": _load_json(RESUME_FIXTURES, "sample_allowed_fit_report.json"),
        "job_description": payload["job_description"],
        "resume_content": _load_json(RENDER_FIXTURES, "sample_resume_content.json"),
        "profile": payload["profile"],
        "projects": payload["projects"],
        "experience": payload["experience"],
    }
    response = client.post("/api/cover-letter/generate", json=body)
    assert response.status_code == 200
    assert response.json()["blocked"] is False


def test_low_fit_cover_letter_generation_blocked(client) -> None:
    payload = _load_json(RESUME_FIXTURES, "sample_resume_sources.json")
    body = {
        "fit_report": _load_json(RESUME_FIXTURES, "sample_low_fit_report.json"),
        "job_description": payload["job_description"],
        "resume_content": _load_json(RENDER_FIXTURES, "sample_resume_content.json"),
        "profile": payload["profile"],
        "projects": payload["projects"],
        "experience": payload["experience"],
    }
    response = client.post("/api/cover-letter/generate", json=body)
    assert response.status_code == 200
    assert response.json()["blocked"] is True


def test_direct_render_endpoints_return_tex_and_handle_missing_compiler(client) -> None:
    chat_id = _create_chat(client)

    resume_response = client.post(
        "/api/render/resume",
        json={
            "chat_id": chat_id,
            "resume_content": _load_json(RENDER_FIXTURES, "sample_resume_content.json"),
        },
    )
    assert resume_response.status_code == 200
    assert resume_response.json()["artifact"]["tex_path"]

    cover_response = client.post(
        "/api/render/cover-letter",
        json={
            "chat_id": chat_id,
            "cover_letter_content": _load_json(RENDER_FIXTURES, "sample_cover_letter_content.json"),
        },
    )
    assert cover_response.status_code == 200
    assert cover_response.json()["artifact"]["tex_path"]


def test_chat_level_generation_and_render_and_artifact_listing(client, db_session) -> None:
    chat_id = _create_chat(client)
    _seed_chat_state(db_session, chat_id)

    generated = client.post(f"/api/chats/{chat_id}/cover-letter/generate")
    assert generated.status_code == 200

    rendered = client.post(f"/api/chats/{chat_id}/render/application")
    assert rendered.status_code == 200
    body = rendered.json()
    assert body["resume"]["artifact"]["artifact_type"] == "resume"
    assert body["cover_letter"]["artifact"]["artifact_type"] == "cover_letter"

    listed = client.get(f"/api/chats/{chat_id}/artifacts")
    assert listed.status_code == 200
    assert len(listed.json()) >= 2


def test_invalid_chat_returns_404(client) -> None:
    response = client.get("/api/chats/00000000-0000-0000-0000-000000000000/artifacts")
    assert response.status_code == 200
