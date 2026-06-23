import json
from pathlib import Path

import pytest
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import models
from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitAnalysisRequest
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.services.fit_analysis_service import run_fit_analysis

FIT_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "fit"


def _load_jd(name: str) -> JDExtraction:
    payload = json.loads((FIT_FIXTURES / name).read_text(encoding="utf-8"))
    return JDExtraction.model_validate(payload)


def _load_profile() -> ProfileExtraction:
    payload = json.loads((FIT_FIXTURES / "high_fit_profile.json").read_text(encoding="utf-8"))
    return ProfileExtraction.model_validate(payload)


def _load_projects() -> list[ProjectExtraction]:
    payload = json.loads((FIT_FIXTURES / "high_fit_projects.json").read_text(encoding="utf-8"))
    return [ProjectExtraction.model_validate(item) for item in payload]


def _load_experience() -> list[ExperienceRoleExtraction]:
    payload = json.loads((FIT_FIXTURES / "high_fit_experience.json").read_text(encoding="utf-8"))
    return [ExperienceRoleExtraction.model_validate(item) for item in payload]


def _create_chat(db_session: Session) -> models.Chat:
    chat = models.Chat(company_name="Pond & Company", job_title="AI Engineer")
    db_session.add(chat)
    db_session.commit()
    db_session.refresh(chat)
    return chat


def test_fit_analysis_persists_report_and_selected_projects(db_session: Session) -> None:
    chat = _create_chat(db_session)
    response = run_fit_analysis(
        db_session,
        FitAnalysisRequest(
            chat_id=chat.id,
            job_description=_load_jd("high_fit_jd.json"),
            profile=_load_profile(),
            projects=_load_projects(),
            experience=_load_experience(),
        ),
    )

    assert response.report.id is not None
    assert response.report.overall_score >= 60.0

    persisted_count = db_session.scalar(select(func.count()).select_from(models.FitReport))
    selected_count = db_session.scalar(select(func.count()).select_from(models.SelectedProject))
    assert persisted_count == 1
    assert selected_count == 4


def test_low_fit_persists_without_selected_projects(db_session: Session) -> None:
    chat = _create_chat(db_session)
    response = run_fit_analysis(
        db_session,
        FitAnalysisRequest(
            chat_id=chat.id,
            job_description=_load_jd("low_fit_jd.json"),
            profile=_load_profile(),
            projects=_load_projects(),
            experience=_load_experience(),
        ),
    )

    assert response.report.overall_score < 60.0
    assert response.report.resume_generation_allowed is False
    assert response.report.cover_letter_generation_allowed is False

    selected_count = db_session.scalar(select(func.count()).select_from(models.SelectedProject))
    assert selected_count == 0


def test_fit_analysis_requires_chat_id(db_session: Session) -> None:
    with pytest.raises(HTTPException) as exc:
        run_fit_analysis(
            db_session,
            FitAnalysisRequest(
                job_description=_load_jd("high_fit_jd.json"),
                profile=_load_profile(),
                projects=_load_projects(),
                experience=_load_experience(),
            ),
        )
    assert exc.value.status_code == 400


def test_fit_analysis_requires_existing_chat(db_session: Session) -> None:
    with pytest.raises(HTTPException) as exc:
        run_fit_analysis(
            db_session,
            FitAnalysisRequest(
                chat_id="00000000-0000-0000-0000-000000000000",
                job_description=_load_jd("high_fit_jd.json"),
                profile=_load_profile(),
                projects=_load_projects(),
                experience=_load_experience(),
            ),
        )
    assert exc.value.status_code == 404