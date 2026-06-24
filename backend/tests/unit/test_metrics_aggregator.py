import json
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from app.db import models
from app.models.chat import ChatCreate
from app.models.dashboard import DashboardFilter
from app.services.chat_service import create_chat
from app.services.metrics.metrics_aggregator import (
    aggregate_metric_summaries,
    aggregate_quality_metrics,
)

DASHBOARD_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "dashboard"
)
RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _chat(db: Session, company: str = "Pond & Company", title: str = "AI Engineer") -> str:
    return create_chat(db, ChatCreate(company_name=company, job_title=title)).id


def _seed_metrics(db: Session, chat_id: str | None) -> None:
    rows = json.loads((DASHBOARD_FIXTURES / "sample_metrics.json").read_text("utf-8"))
    for row in rows:
        payload = row.get("payload")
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
                unsupported_claim_count=row.get("unsupported_claim_count", 0),
                validation_error_count=row.get("validation_error_count", 0),
                payload_json=json.dumps(payload) if payload is not None else None,
            )
        )
    db.commit()


def _seed_supporting_records(db: Session, chat_id: str) -> None:
    raw = json.loads((RESUME_FIXTURES / "sample_resume_with_fake_github.json").read_text("utf-8"))
    raw["projects"][0]["github_url"] = "https://github.com/example/claims-triage-copilot"
    db.add(
        models.ResumeContentRecord(
            chat_id=chat_id, payload_json=json.dumps(raw), validation_status="valid"
        )
    )
    db.add(
        models.CoverLetterContentRecord(
            chat_id=chat_id, payload_json=json.dumps({"x": 1}), validation_status="valid"
        )
    )
    for level in ("high", "medium", "low", "low"):
        db.add(
            models.ClaimRiskRecord(
                chat_id=chat_id,
                artifact_type="resume_bullet",
                risk_level=level,
                payload_json=json.dumps({"claim_text": "x", "risk_level": level}),
            )
        )
    db.commit()


def test_aggregator_computes_all_fifteen_metrics(db_session: Session) -> None:
    chat_id = _chat(db_session)
    _seed_metrics(db_session, chat_id)
    _seed_supporting_records(db_session, chat_id)

    metrics = aggregate_quality_metrics(db_session)
    values = {m.name: m for m in metrics.as_list()}
    assert len(values) == 15

    assert values["jd_parsing_accuracy"].value == pytest.approx(66.6667, abs=1e-3)
    assert values["profile_extraction_accuracy"].value == 100.0
    assert values["fit_score_consistency"].value == 100.0
    assert values["unsupported_claim_rate"].value == 50.0  # (high+medium)/4
    assert values["hallucination_rate"].value == 25.0  # high/4
    assert values["resume_compile_success_rate"].value == 50.0
    assert values["cover_letter_compile_success_rate"].value == 100.0
    assert values["one_page_success_rate"].value == 100.0
    assert values["ats_keyword_coverage"].value == 85.0
    assert values["project_selection_relevance"].available is True
    assert values["user_edit_rate"].value == 1.0  # 2 edits / 2 artifacts
    assert values["time_to_generate_application_package"].value == 1500.0
    assert values["validation_warning_frequency"].value == 3.0
    assert values["latex_compile_error_frequency"].value == pytest.approx(0.3333, abs=1e-3)
    assert values["cross_document_consistency_score"].value == pytest.approx(66.6667, abs=1e-3)


def test_missing_data_returns_null_with_warning(db_session: Session) -> None:
    metrics = aggregate_quality_metrics(db_session)
    jd = metrics.jd_parsing_accuracy
    assert jd.value is None
    assert jd.available is False
    assert jd.warning


def test_filters_apply(db_session: Session) -> None:
    chat_id = _chat(db_session)
    _seed_metrics(db_session, chat_id)
    summaries = aggregate_metric_summaries(
        db_session, DashboardFilter(stage="fit_analysis")
    )
    assert summaries
    assert all(item.stage == "fit_analysis" for item in summaries)


def test_company_filter_excludes_other_chats(db_session: Session) -> None:
    chat_a = _chat(db_session, company="Pond & Company")
    chat_b = _chat(db_session, company="Other Corp")
    _seed_metrics(db_session, chat_a)
    _seed_metrics(db_session, chat_b)

    filtered = aggregate_quality_metrics(
        db_session, DashboardFilter(company="Pond & Company")
    )
    unfiltered = aggregate_quality_metrics(db_session)
    # Filtered JD accuracy is computed over fewer rows than the unfiltered set.
    assert filtered.jd_parsing_accuracy.sample_size == 3
    assert unfiltered.jd_parsing_accuracy.sample_size == 6


def test_aggregation_is_deterministic(db_session: Session) -> None:
    chat_id = _chat(db_session)
    _seed_metrics(db_session, chat_id)
    first = aggregate_quality_metrics(db_session).model_dump()
    second = aggregate_quality_metrics(db_session).model_dump()
    assert first == second
