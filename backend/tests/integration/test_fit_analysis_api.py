import json
from pathlib import Path

FIT_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "fit"


def _load_json(name: str):
    return json.loads((FIT_FIXTURES / name).read_text(encoding="utf-8"))


def _create_chat(client) -> str:
    response = client.post(
        "/api/chats",
        json={"company_name": "Pond & Company", "job_title": "AI Engineer"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def _payload(jd_name: str) -> dict:
    return {
        "job_description": _load_json(jd_name),
        "profile": _load_json("high_fit_profile.json"),
        "projects": _load_json("high_fit_projects.json"),
        "experience": _load_json("high_fit_experience.json"),
    }


def test_fit_analysis_run_get_and_list(client) -> None:
    chat_id = _create_chat(client)

    create = client.post(f"/api/chats/{chat_id}/fit-analysis", json=_payload("high_fit_jd.json"))
    assert create.status_code == 200

    body = create.json()["report"]
    report_id = body["id"]
    assert body["overall_score"] >= 60.0
    assert len(body["top_project_candidates"]) == 4

    fetch = client.get(f"/api/chats/{chat_id}/fit-analysis/{report_id}")
    assert fetch.status_code == 200
    assert fetch.json()["report"]["overall_score"] == body["overall_score"]

    listing = client.get(f"/api/chats/{chat_id}/fit-analysis")
    assert listing.status_code == 200
    reports = listing.json()
    assert len(reports) == 1
    assert reports[0]["overall_score"] == body["overall_score"]


def test_fit_analysis_low_fit_blocks_generation(client) -> None:
    chat_id = _create_chat(client)
    create = client.post(f"/api/chats/{chat_id}/fit-analysis", json=_payload("low_fit_jd.json"))
    assert create.status_code == 200

    report = create.json()["report"]
    assert report["overall_score"] < 60.0
    assert report["resume_generation_allowed"] is False
    assert report["cover_letter_generation_allowed"] is False
    assert report["top_project_candidates"] == []