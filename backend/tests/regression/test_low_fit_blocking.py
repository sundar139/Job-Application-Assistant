import json
from pathlib import Path

from sqlalchemy import select

from app.db import models
from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeGenerationRequest
from app.services.resume_generation_service import generate_and_persist_resume_content

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _load_json(name: str):
    return json.loads((RESUME_FIXTURES / name).read_text(encoding="utf-8"))


def _load_sources() -> tuple[
    JDExtraction,
    ProfileExtraction,
    list[ProjectExtraction],
    list[ExperienceRoleExtraction],
]:
    payload = _load_json("sample_resume_sources.json")
    return (
        JDExtraction.model_validate(payload["job_description"]),
        ProfileExtraction.model_validate(payload["profile"]),
        [ProjectExtraction.model_validate(item) for item in payload["projects"]],
        [ExperienceRoleExtraction.model_validate(item) for item in payload["experience"]],
    )


def test_low_fit_blocks_resume_generation() -> None:
    fit_report = _load_json("sample_low_fit_report.json")
    assert fit_report["overall_score"] < 60.0
    assert fit_report["resume_generation_allowed"] is False
    assert fit_report["cover_letter_generation_allowed"] is False


def test_low_fit_does_not_persist_resume_content(db_session) -> None:
    chat = models.Chat(company_name="Pond & Company", job_title="AI Engineer")
    db_session.add(chat)
    db_session.commit()

    jd, profile, projects, experience = _load_sources()
    response = generate_and_persist_resume_content(
        db_session,
        ResumeGenerationRequest(
            chat_id=chat.id,
            fit_report=_load_json("sample_low_fit_report.json"),
            job_description=jd,
            profile=profile,
            projects=projects,
            experience=experience,
        ),
    )

    assert response.blocked is True
    assert response.resume_content is None

    persisted = db_session.scalars(
        select(models.ResumeContentRecord).where(models.ResumeContentRecord.chat_id == chat.id)
    ).all()
    assert persisted == []