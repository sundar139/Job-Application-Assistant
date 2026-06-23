import json
from pathlib import Path

from app.db import models
from app.services.scoring.fit_scorer import score_fit_report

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


def _direct_payload(score: float = 80.0) -> dict:
    jd = _load_json("high_fit_jd.json")
    profile = _load_json("high_fit_profile.json")
    projects = _load_json("high_fit_projects.json")
    experience = _load_json("high_fit_experience.json")

    from app.models.experience import ExperienceRoleExtraction
    from app.models.jd import JDExtraction
    from app.models.profile import ProfileExtraction
    from app.models.project import ProjectExtraction

    fit = score_fit_report(
        jd=JDExtraction.model_validate(jd),
        profile=ProfileExtraction.model_validate(profile),
        projects=[ProjectExtraction.model_validate(item) for item in projects],
        experience=[ExperienceRoleExtraction.model_validate(item) for item in experience],
    )
    if score < 60.0:
        low_jd = _load_json("low_fit_jd.json")
        fit = score_fit_report(
            jd=JDExtraction.model_validate(low_jd),
            profile=ProfileExtraction.model_validate(profile),
            projects=[ProjectExtraction.model_validate(item) for item in projects],
            experience=[ExperienceRoleExtraction.model_validate(item) for item in experience],
        )

    return {
        "fit_report": fit.model_dump(mode="json"),
        "job_description": jd if score >= 60.0 else _load_json("low_fit_jd.json"),
        "profile": profile,
        "projects": projects,
        "experience": experience,
    }


def test_direct_allowed_request_generates_resume_content(client) -> None:
    response = client.post("/api/resume/generate", json=_direct_payload(80.0))
    assert response.status_code == 200
    body = response.json()
    assert body["blocked"] is False
    assert body["resume_content"] is not None


def test_direct_low_fit_request_blocks_generation(client) -> None:
    response = client.post("/api/resume/generate", json=_direct_payload(50.0))
    assert response.status_code == 200
    body = response.json()
    assert body["blocked"] is True
    assert body["resume_content"] is None


def test_chat_level_generate_and_latest_and_ats(client, db_session) -> None:
    chat_id = _create_chat(client)

    jd = _load_json("high_fit_jd.json")
    profile = _load_json("high_fit_profile.json")
    projects = _load_json("high_fit_projects.json")
    experience = _load_json("high_fit_experience.json")

    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="job_description",
            payload_json=json.dumps(jd),
            validation_status="valid",
        )
    )
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="resume",
            payload_json=json.dumps(profile),
            validation_status="valid",
        )
    )
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="projects",
            payload_json=json.dumps(projects),
            validation_status="valid",
        )
    )
    db_session.add(
        models.StructuredExtraction(
            chat_id=chat_id,
            extraction_kind="experience",
            payload_json=json.dumps(experience),
            validation_status="valid",
        )
    )

    from app.models.experience import ExperienceRoleExtraction
    from app.models.jd import JDExtraction
    from app.models.profile import ProfileExtraction
    from app.models.project import ProjectExtraction

    fit = score_fit_report(
        jd=JDExtraction.model_validate(jd),
        profile=ProfileExtraction.model_validate(profile),
        projects=[ProjectExtraction.model_validate(item) for item in projects],
        experience=[ExperienceRoleExtraction.model_validate(item) for item in experience],
    )
    db_session.add(
        models.FitReport(
            chat_id=chat_id,
            summary=json.dumps(fit.model_dump(mode="json")),
        )
    )
    db_session.commit()

    generate = client.post(f"/api/chats/{chat_id}/resume/generate")
    assert generate.status_code == 200
    assert generate.json()["blocked"] is False

    latest = client.get(f"/api/chats/{chat_id}/resume/latest")
    assert latest.status_code == 200
    assert len(latest.json()["projects"]) == 4

    ats = client.get(f"/api/chats/{chat_id}/resume/ats")
    assert ats.status_code == 200
    assert "required_keyword_coverage_percent" in ats.json()


def test_invalid_chat_id_returns_404_for_latest(client) -> None:
    response = client.get("/api/chats/00000000-0000-0000-0000-000000000000/resume/latest")
    assert response.status_code == 404


def test_missing_fit_report_returns_clean_validation_error(client, db_session) -> None:
    chat_id = _create_chat(client)
    response = client.post(f"/api/chats/{chat_id}/resume/generate")
    assert response.status_code == 400
    assert "Missing fit report" in response.json()["detail"]
