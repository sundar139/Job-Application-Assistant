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


def _seed_jd_profile(db_session, chat_id: str) -> None:
    payload = _load("sample_strategy_sources.json")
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
    db_session.commit()


def test_linkedin_queries_returns_manual_strings(client) -> None:
    response = client.post(
        "/api/networking/linkedin-queries",
        json={
            "company_name": "Pond & Company",
            "job_title": "AI Engineer",
            "role_keywords": ["Machine Learning Engineer"],
            "has_ksu_education": True,
        },
    )
    assert response.status_code == 200
    queries = response.json()
    assert queries
    for item in queries:
        assert isinstance(item["query"], str)
        assert "site:linkedin.com/in" in item["query"]
        assert "http://" not in item["query"].lower()
        assert "https://" not in item["query"].lower()
    assert any(item["category"] == "alumni" for item in queries)


def test_chat_networking_generate_and_latest(client, db_session) -> None:
    chat_id = _create_chat(client)
    _seed_jd_profile(db_session, chat_id)

    generate = client.post(f"/api/chats/{chat_id}/networking/generate")
    assert generate.status_code == 200
    body = generate.json()
    assert body["search_queries"]
    assert body["warnings"]

    latest = client.get(f"/api/chats/{chat_id}/networking/latest")
    assert latest.status_code == 200
    assert latest.json()["company_name"] == "Pond & Company"


def test_contact_crud(client) -> None:
    chat_id = _create_chat(client)

    create = client.post(
        f"/api/chats/{chat_id}/contacts",
        json={
            "company": "Pond & Company",
            "role_or_title": "Recruiter",
            "source": "manual_search",
            "priority": "high",
            "status": "to_find",
        },
    )
    assert create.status_code == 201
    contact_id = create.json()["id"]

    listing = client.get(f"/api/chats/{chat_id}/contacts")
    assert listing.status_code == 200
    assert len(listing.json()) == 1

    patch = client.patch(
        f"/api/contacts/{contact_id}",
        json={"status": "contacted", "notes": "Sent a message"},
    )
    assert patch.status_code == 200
    assert patch.json()["status"] == "contacted"
    assert patch.json()["last_contacted_at"] is not None

    delete = client.delete(f"/api/contacts/{contact_id}")
    assert delete.status_code == 204

    listing_after = client.get(f"/api/chats/{chat_id}/contacts")
    assert listing_after.json() == []


def test_contact_invalid_status_returns_422(client) -> None:
    chat_id = _create_chat(client)
    response = client.post(
        f"/api/chats/{chat_id}/contacts",
        json={
            "company": "Pond & Company",
            "source": "manual_search",
            "status": "not_real",
        },
    )
    assert response.status_code == 422


def test_create_contact_invalid_chat_returns_404(client) -> None:
    response = client.post(
        "/api/chats/00000000-0000-0000-0000-000000000000/contacts",
        json={"company": "Pond & Company", "source": "manual_search"},
    )
    assert response.status_code == 404


def test_networking_latest_missing_returns_404(client) -> None:
    response = client.get(
        "/api/chats/00000000-0000-0000-0000-000000000000/networking/latest"
    )
    assert response.status_code == 404
