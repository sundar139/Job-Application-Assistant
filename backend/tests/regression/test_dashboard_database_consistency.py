"""Regression: dashboard numbers match the database exactly and include all 15 metrics."""

import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.models.chat import ChatCreate
from app.models.metrics import QUALITY_METRIC_NAMES
from app.services.chat_service import create_chat
from app.services.dashboard.dashboard_snapshot_service import build_dashboard_snapshot

DASHBOARD_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "dashboard"
)


def _seed(db: Session, chat_id: str) -> list[dict]:
    rows = json.loads((DASHBOARD_FIXTURES / "sample_metrics.json").read_text("utf-8"))
    for row in rows:
        db.add(
            models.EvaluationMetricRecord(
                chat_id=chat_id,
                stage=row["stage"],
                metric_name=row["metric_name"],
                metric_value=row.get("metric_value"),
                metric_unit=row["metric_unit"],
                status=row["status"],
                duration_ms=row.get("duration_ms"),
                warning_count=row.get("warning_count", 0),
            )
        )
    db.commit()
    return rows


def test_snapshot_contains_all_fifteen_metrics(db_session: Session) -> None:
    chat = create_chat(
        db_session,
        ChatCreate(company_name="Pond & Company", job_title="AI Engineer"),
    )
    _seed(db_session, chat.id)
    snapshot = build_dashboard_snapshot(db_session)
    names = {metric.name for metric in snapshot.quality_metrics.as_list()}
    assert names == set(QUALITY_METRIC_NAMES)
    assert len(names) == 15


def test_metric_summary_counts_match_database(db_session: Session) -> None:
    chat = create_chat(
        db_session,
        ChatCreate(company_name="Pond & Company", job_title="AI Engineer"),
    )
    _seed(db_session, chat.id)
    snapshot = build_dashboard_snapshot(db_session)

    for summary in snapshot.metric_summaries:
        db_count = len(
            db_session.scalars(
                select(models.EvaluationMetricRecord).where(
                    models.EvaluationMetricRecord.metric_name == summary.metric_name
                )
            ).all()
        )
        assert summary.count == db_count


def test_resume_compile_rate_matches_raw_rows(db_session: Session) -> None:
    chat = create_chat(
        db_session,
        ChatCreate(company_name="Pond & Company", job_title="AI Engineer"),
    )
    _seed(db_session, chat.id)
    snapshot = build_dashboard_snapshot(db_session)

    rows = db_session.scalars(
        select(models.EvaluationMetricRecord).where(
            models.EvaluationMetricRecord.metric_name == "resume_compile"
        )
    ).all()
    success = sum(1 for row in rows if row.status == "success")
    expected = round(100.0 * success / len(rows), 4)
    assert snapshot.quality_metrics.resume_compile_success_rate.value == expected
