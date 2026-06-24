import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.db import models
from app.models.chat import ChatCreate
from app.models.dashboard import DashboardFilter
from app.models.metrics import QUALITY_METRIC_NAMES
from app.services.chat_service import create_chat
from app.services.dashboard.dashboard_snapshot_service import build_dashboard_snapshot
from app.services.metrics.dashboard_service import build_application_history

DASHBOARD_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "dashboard"
)


def _chat(db: Session, company: str = "Pond & Company", title: str = "AI Engineer") -> str:
    return create_chat(db, ChatCreate(company_name=company, job_title=title)).id


def _seed_metrics(db: Session, chat_id: str) -> None:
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


def test_snapshot_includes_all_fifteen_metrics(db_session: Session) -> None:
    chat_id = _chat(db_session)
    _seed_metrics(db_session, chat_id)
    snapshot = build_dashboard_snapshot(db_session)
    names = {m.name for m in snapshot.quality_metrics.as_list()}
    assert names == set(QUALITY_METRIC_NAMES)


def test_empty_db_returns_warnings_not_zeros(db_session: Session) -> None:
    snapshot = build_dashboard_snapshot(db_session)
    assert snapshot.warnings
    for metric in snapshot.quality_metrics.as_list():
        assert metric.value is None
        assert metric.available is False


def test_displayed_summary_matches_database(db_session: Session) -> None:
    chat_id = _chat(db_session)
    _seed_metrics(db_session, chat_id)
    snapshot = build_dashboard_snapshot(db_session)

    jd_summary = next(
        item
        for item in snapshot.metric_summaries
        if item.metric_name == "job_description_extraction"
    )
    # Three job_description_extraction rows were logged; two succeeded.
    assert jd_summary.count == 3
    assert jd_summary.success_count == 2
    assert jd_summary.failed_count == 1


def test_application_history_counts_chats(db_session: Session) -> None:
    chat_id = _chat(db_session)
    _seed_metrics(db_session, chat_id)
    history = build_application_history(db_session)
    assert history.total_chats == 1
    assert history.items[0].chat_id == chat_id


def test_snapshot_persist_writes_record(db_session: Session) -> None:
    chat_id = _chat(db_session)
    _seed_metrics(db_session, chat_id)
    build_dashboard_snapshot(db_session, DashboardFilter(), persist=True)
    rows = db_session.query(models.DashboardSnapshotRecord).all()
    assert len(rows) == 1
