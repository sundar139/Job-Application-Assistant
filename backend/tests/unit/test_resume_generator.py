import json
from pathlib import Path

from app.db import models
from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeGenerationRequest
from app.services.resume_generation_service import (
    generate_and_persist_resume_content,
    get_latest_resume_content,
)
from app.services.scoring.fit_scorer import score_fit_report

FIT_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "fit"


def _load_json(name: str):
    return json.loads((FIT_FIXTURES / name).read_text(encoding="utf-8"))


def _sources() -> tuple[
    JDExtraction,
    ProfileExtraction,
    list[ProjectExtraction],
    list[ExperienceRoleExtraction],
]:
    jd = JDExtraction.model_validate(_load_json("high_fit_jd.json"))
    profile = ProfileExtraction.model_validate(_load_json("high_fit_profile.json"))
    projects = [
        ProjectExtraction.model_validate(item)
        for item in _load_json("high_fit_projects.json")
    ]
    experience = [
        ExperienceRoleExtraction.model_validate(item)
        for item in _load_json("high_fit_experience.json")
    ]
    return jd, profile, projects, experience


def _fit_report(score: float = 80.0):
    jd, profile, projects, experience = _sources()
    if score >= 60.0:
        return score_fit_report(
            jd=jd,
            profile=profile,
            projects=projects,
            experience=experience,
        )

    # Intentionally use low-fit fixture to enforce generation blocking rules.
    low_jd = JDExtraction.model_validate(_load_json("low_fit_jd.json"))
    return score_fit_report(
        jd=low_jd,
        profile=profile,
        projects=projects,
        experience=experience,
    )


def test_allowed_fit_generates_resume_content(db_session) -> None:
    chat = models.Chat(company_name="Pond & Company", job_title="AI Engineer")
    db_session.add(chat)
    db_session.commit()
    db_session.refresh(chat)

    jd, profile, projects, experience = _sources()
    response = generate_and_persist_resume_content(
        db_session,
        ResumeGenerationRequest(
            chat_id=chat.id,
            fit_report=_fit_report(80.0),
            job_description=jd,
            profile=profile,
            projects=projects,
            experience=experience,
        ),
    )

    assert response.blocked is False
    assert response.resume_content is not None
    assert len(response.resume_content.projects) == 4


def test_low_fit_blocks_generation(db_session) -> None:
    chat = models.Chat(company_name="Pond & Company", job_title="AI Engineer")
    db_session.add(chat)
    db_session.commit()
    db_session.refresh(chat)

    jd, profile, projects, experience = _sources()
    response = generate_and_persist_resume_content(
        db_session,
        ResumeGenerationRequest(
            chat_id=chat.id,
            fit_report=_fit_report(50.0),
            job_description=jd,
            profile=profile,
            projects=projects,
            experience=experience,
        ),
    )

    assert response.blocked is True
    assert response.resume_content is None


def test_generated_content_structure_rules(db_session) -> None:
    chat = models.Chat(company_name="Pond & Company", job_title="AI Engineer")
    db_session.add(chat)
    db_session.commit()
    db_session.refresh(chat)

    jd, profile, projects, experience = _sources()
    response = generate_and_persist_resume_content(
        db_session,
        ResumeGenerationRequest(
            chat_id=chat.id,
            fit_report=_fit_report(80.0),
            job_description=jd,
            profile=profile,
            projects=projects,
            experience=experience,
        ),
    )

    assert response.resume_content is not None
    content = response.resume_content
    assert all(len(item.bullets) == 2 for item in content.projects)
    for role in content.experience:
        if role.title.lower() == "research assistant":
            assert len(role.bullets) == 3
        else:
            assert len(role.bullets) == 2


def test_header_and_education_copied_from_source(db_session) -> None:
    chat = models.Chat(company_name="Pond & Company", job_title="AI Engineer")
    db_session.add(chat)
    db_session.commit()
    db_session.refresh(chat)

    jd, profile, projects, experience = _sources()
    response = generate_and_persist_resume_content(
        db_session,
        ResumeGenerationRequest(
            chat_id=chat.id,
            fit_report=_fit_report(80.0),
            job_description=jd,
            profile=profile,
            projects=projects,
            experience=experience,
        ),
    )

    assert response.resume_content is not None
    assert response.resume_content.header.full_name == profile.contact.name
    assert response.resume_content.education[0].degree == profile.education[0].degree


def test_generated_artifact_is_persisted_and_latest_retrievable(db_session) -> None:
    chat = models.Chat(company_name="Pond & Company", job_title="AI Engineer")
    db_session.add(chat)
    db_session.commit()
    db_session.refresh(chat)

    jd, profile, projects, experience = _sources()
    response = generate_and_persist_resume_content(
        db_session,
        ResumeGenerationRequest(
            chat_id=chat.id,
            fit_report=_fit_report(80.0),
            job_description=jd,
            profile=profile,
            projects=projects,
            experience=experience,
        ),
    )

    assert response.resume_content is not None
    latest = get_latest_resume_content(db_session, chat.id)
    assert latest is not None
    assert latest.header.full_name == response.resume_content.header.full_name
