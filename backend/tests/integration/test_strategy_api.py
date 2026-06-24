import json
from pathlib import Path

from app.db import models

STRATEGY_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "strategy"
)


def _load(name: str) -> dict:
    return json.loads((STRATEGY_FIXTURES / name).read_text(encoding="utf-8"))


def _create_chat(client) -> str:
    response = client.post(
        "/api/chats",
        json={"company_name": "Pond & Company", "job_title": "AI Engineer"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def _direct_body(name: str = "sample_strategy_sources.json") -> dict:
    payload = _load(name)
    return {"chat_id": None, **payload}


def _seed_chat_sources(db_session, chat_id: str, name: str) -> None:
    payload = _load(name)
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="job_description",
            payload_json=json.dumps(payload["job_description"]),
            validation_status="valid",
        )
    )
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="resume",
            payload_json=json.dumps(payload["profile"]),
            validation_status="valid",
        )
    )
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="projects",
            payload_json=json.dumps(payload["projects"]),
            validation_status="valid",
        )
    )
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="experience",
            payload_json=json.dumps(payload["experience"]),
            validation_status="valid",
        )
    )
    db_session.add(
        models.FitReport(
            chat_id=chat_id,
            summary=json.dumps(payload["fit_report"]),
        )
    )
    db_session.add(
        models.ResumeContentRecord(
            chat_id=chat_id,
            payload_json=json.dumps(payload["resume_content"]),
            validation_status="valid",
        )
    )
    db_session.commit()


def test_direct_strategy_generation(client) -> None:
    response = client.post("/api/strategy/generate", json=_direct_body())
    assert response.status_code == 200
    body = response.json()
    assert body["blocked"] is False
    package = body["strategy_package"]
    assert package["application_strategy"]["application_recommendation"] == "apply"
    assert len(package["emails"]) == 8


def test_direct_all_eight_email_types(client) -> None:
    response = client.post("/api/emails/generate", json=_direct_body())
    assert response.status_code == 200
    body = response.json()
    assert body["blocked"] is False
    assert len(body["emails"]) == 8
    for email in body["emails"]:
        assert len(email["subject"]) <= 50
        assert 100 <= email["word_count"] <= 300


def test_direct_low_fit_blocks_submission_email(client) -> None:
    response = client.post(
        "/api/emails/generate", json=_direct_body("sample_low_fit_strategy_sources.json")
    )
    assert response.status_code == 200
    body = response.json()
    produced = {email["email_type"] for email in body["emails"]}
    assert "application_submission" not in produced
    assert "application_submission" in body["blocked_email_types"]


def test_chat_level_strategy_persists_and_latest(client, db_session) -> None:
    chat_id = _create_chat(client)
    _seed_chat_sources(db_session, chat_id, "sample_strategy_sources.json")

    generate = client.post(f"/api/chats/{chat_id}/strategy/generate")
    assert generate.status_code == 200
    assert generate.json()["blocked"] is False

    latest = client.get(f"/api/chats/{chat_id}/strategy/latest")
    assert latest.status_code == 200
    assert latest.json()["company_name"] == "Pond & Company"

    emails = client.get(f"/api/chats/{chat_id}/emails")
    assert emails.status_code == 200
    assert len(emails.json()) == 8


def test_latest_strategy_missing_returns_404(client) -> None:
    response = client.get(
        "/api/chats/00000000-0000-0000-0000-000000000000/strategy/latest"
    )
    assert response.status_code == 404


def test_chat_strategy_missing_fit_report_returns_400(client) -> None:
    chat_id = _create_chat(client)
    response = client.post(f"/api/chats/{chat_id}/strategy/generate")
    assert response.status_code == 400
    assert "fit report" in response.json()["detail"].lower()
