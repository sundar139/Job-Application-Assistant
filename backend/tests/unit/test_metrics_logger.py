import json

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.models.chat import ChatCreate
from app.models.metrics import METRIC_STAGES
from app.services.chat_service import create_chat
from app.services.metrics import metrics_logger


def _chat(db: Session) -> str:
    return create_chat(db, ChatCreate(company_name="Pond & Company", job_title="AI Engineer")).id


def _count(db: Session) -> int:
    return len(db.scalars(select(models.EvaluationMetricRecord)).all())


def test_log_metric_persists_with_chat_and_timestamp(db_session: Session) -> None:
    chat_id = _chat(db_session)
    metric = metrics_logger.log_metric(
        db_session,
        stage="resume_generation",
        metric_name="resume_generation",
        metric_unit="bool",
        metric_value=1.0,
        chat_id=chat_id,
    )
    assert metric is not None
    assert metric.id is not None
    assert metric.chat_id == chat_id
    assert metric.created_at is not None


def test_every_stage_can_write_a_metric(db_session: Session) -> None:
    chat_id = _chat(db_session)
    for stage in METRIC_STAGES:
        result = metrics_logger.log_metric(
            db_session,
            stage=stage,
            metric_name=f"{stage}_metric",
            metric_unit="count",
            metric_value=1.0,
            chat_id=chat_id,
        )
        assert result is not None
    assert _count(db_session) == len(METRIC_STAGES)


def test_logging_failure_does_not_crash_pipeline(
    db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    def boom() -> None:
        raise RuntimeError("commit failed")

    monkeypatch.setattr(db_session, "commit", boom)
    result = metrics_logger.log_metric(
        db_session,
        stage="fit_analysis",
        metric_name="fit_score",
        metric_unit="score",
        metric_value=80.0,
    )
    assert result is None


def test_validation_summary_logs_counts(db_session: Session) -> None:
    chat_id = _chat(db_session)
    metric = metrics_logger.log_validation_summary(
        db_session,
        chat_id=chat_id,
        warning_count=3,
        unsupported_claim_count=1,
        validation_error_count=2,
        is_valid=False,
    )
    assert metric is not None
    assert metric.warning_count == 3
    assert metric.unsupported_claim_count == 1
    assert metric.validation_error_count == 2
    assert metric.status == "warning"


def test_compile_result_logs_success_and_page_count(db_session: Session) -> None:
    chat_id = _chat(db_session)
    metric = metrics_logger.log_compile_result(
        db_session,
        artifact_type="resume",
        success=True,
        chat_id=chat_id,
        page_count=1,
    )
    assert metric is not None
    assert metric.status == "success"
    assert metric.payload_json is not None
    payload = json.loads(metric.payload_json)
    assert payload["page_count"] == 1
    assert payload["success"] is True


def test_user_edit_does_not_store_private_content(db_session: Session) -> None:
    chat_id = _chat(db_session)
    metric = metrics_logger.log_user_edit(
        db_session,
        chat_id=chat_id,
        artifact_type="resume_content",
        field_path="projects[0].bullets[1]",
    )
    assert metric is not None
    payload = json.loads(metric.payload_json or "{}")
    assert payload["field_path"] == "projects[0].bullets[1]"
    # Only the field path and artifact type are stored, never edited body text.
    assert set(payload.keys()) == {"artifact_type", "field_path"}
