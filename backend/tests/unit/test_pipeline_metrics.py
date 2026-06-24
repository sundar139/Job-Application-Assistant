import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.models.chat import ChatCreate
from app.models.fit import FitReport
from app.models.resume import ResumeContent
from app.services.chat_service import create_chat
from app.services.metrics import pipeline_metrics

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"
STRATEGY_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "strategy"
)


def _chat(db: Session) -> str:
    return create_chat(db, ChatCreate(company_name="Pond & Company", job_title="AI Engineer")).id


def _rows(db: Session, stage: str) -> list[models.EvaluationMetricRecord]:
    return list(
        db.scalars(
            select(models.EvaluationMetricRecord).where(
                models.EvaluationMetricRecord.stage == stage
            )
        ).all()
    )


def _resume_content() -> ResumeContent:
    raw = json.loads((RESUME_FIXTURES / "sample_resume_with_fake_github.json").read_text("utf-8"))
    raw["projects"][0]["github_url"] = "https://github.com/example/claims-triage-copilot"
    return ResumeContent.model_validate(raw)


def test_record_extraction_writes_row(db_session: Session) -> None:
    chat_id = _chat(db_session)
    warning = pipeline_metrics.record_extraction(
        db_session, chat_id=chat_id, extraction_kind="job_description"
    )
    assert warning is None
    assert len(_rows(db_session, "structured_extraction")) == 1


def test_record_fit_analysis_writes_score(db_session: Session) -> None:
    chat_id = _chat(db_session)
    fit = FitReport.model_validate(
        json.loads((RESUME_FIXTURES / "sample_allowed_fit_report.json").read_text("utf-8"))
    )
    pipeline_metrics.record_fit_analysis(db_session, chat_id=chat_id, report=fit)
    rows = _rows(db_session, "fit_analysis")
    assert len(rows) == 1
    assert rows[0].metric_value == fit.overall_score


def test_record_resume_generation_writes_row(db_session: Session) -> None:
    chat_id = _chat(db_session)
    pipeline_metrics.record_resume_generation(
        db_session, chat_id=chat_id, resume_content=_resume_content()
    )
    rows = _rows(db_session, "resume_generation")
    assert len(rows) == 1
    assert rows[0].metric_value == 1.0


def test_record_resume_generation_blocked(db_session: Session) -> None:
    chat_id = _chat(db_session)
    pipeline_metrics.record_resume_generation(
        db_session, chat_id=chat_id, resume_content=None, blocked=True
    )
    rows = _rows(db_session, "resume_generation")
    assert rows[0].status == "blocked"


def test_record_rendering_logs_compile(db_session: Session) -> None:
    chat_id = _chat(db_session)
    pipeline_metrics.record_rendering(
        db_session, chat_id=chat_id, artifact_type="resume", success=True, page_count=1
    )
    rows = _rows(db_session, "latex_rendering")
    assert len(rows) == 1
    assert rows[0].status == "success"


def test_record_strategy_generation_writes_row(db_session: Session) -> None:
    from app.models.strategy import StrategyGenerationRequest
    from app.services.strategy.strategy_package_service import build_strategy_package

    chat_id = _chat(db_session)
    payload = json.loads((STRATEGY_FIXTURES / "sample_strategy_sources.json").read_text("utf-8"))
    request = StrategyGenerationRequest.model_validate({"chat_id": chat_id, **payload})
    package = build_strategy_package(request).strategy_package
    pipeline_metrics.record_strategy_generation(
        db_session, chat_id=chat_id, strategy_package=package
    )
    rows = _rows(db_session, "strategy_generation")
    assert len(rows) == 1
    assert rows[0].metric_value == 1.0
