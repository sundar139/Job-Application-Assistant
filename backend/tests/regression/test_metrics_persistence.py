"""Regression: pipeline runs persist metric rows with chat IDs and timestamps."""

import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.models.chat import ChatCreate
from app.models.fit import FitReport
from app.models.resume import ResumeGenerationRequest
from app.services.chat_service import create_chat
from app.services.resume_generation_service import generate_and_persist_resume_content

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _load(name: str):
    return json.loads((RESUME_FIXTURES / name).read_text(encoding="utf-8"))


def _chat(db: Session) -> str:
    return create_chat(db, ChatCreate(company_name="Pond & Company", job_title="AI Engineer")).id


def test_resume_generation_writes_a_metric_row(db_session: Session) -> None:
    chat_id = _chat(db_session)
    payload = _load("sample_resume_sources.json")
    request = ResumeGenerationRequest(
        chat_id=chat_id,
        fit_report=FitReport.model_validate(_load("sample_allowed_fit_report.json")),
        job_description=payload["job_description"],
        profile=payload["profile"],
        projects=payload["projects"],
        experience=payload["experience"],
    )
    response = generate_and_persist_resume_content(db_session, request)
    assert response.blocked is False

    rows = db_session.scalars(
        select(models.EvaluationMetricRecord).where(
            models.EvaluationMetricRecord.stage == "resume_generation"
        )
    ).all()
    assert len(rows) >= 1
    row = rows[-1]
    assert row.chat_id == chat_id
    assert row.created_at is not None


def test_blocked_low_fit_generation_still_logs_metric(db_session: Session) -> None:
    chat_id = _chat(db_session)
    payload = _load("sample_resume_sources.json")
    request = ResumeGenerationRequest(
        chat_id=chat_id,
        fit_report=FitReport.model_validate(_load("sample_low_fit_report.json")),
        job_description=payload["job_description"],
        profile=payload["profile"],
        projects=payload["projects"],
        experience=payload["experience"],
    )
    response = generate_and_persist_resume_content(db_session, request)
    assert response.blocked is True
    rows = db_session.scalars(
        select(models.EvaluationMetricRecord).where(
            models.EvaluationMetricRecord.stage == "resume_generation"
        )
    ).all()
    assert any(row.status == "blocked" for row in rows)
