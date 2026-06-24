"""Compute the 15 dashboard quality metrics from persisted local records.

Every metric is derived from database rows (``evaluation_metrics``, ``claim_risks``,
``resume_contents``, ``fit_reports``, ...). When there is not enough data for a metric,
the metric is returned as unavailable with a clear warning rather than a fake zero.
"""

import json

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.db import models
from app.models.dashboard import DashboardFilter
from app.models.metrics import (
    QUALITY_METRIC_NAMES,
    QUALITY_METRIC_UNITS,
    MetricSummary,
    QualityMetric,
    QualityMetricSet,
)

INSUFFICIENT_DATA = "Not enough data"


def _metric(
    name: str,
    value: float | None,
    sample_size: int,
    *,
    warning: str | None = None,
) -> QualityMetric:
    available = value is not None and sample_size > 0
    return QualityMetric(
        name=name,
        value=round(value, 4) if value is not None else None,
        unit=QUALITY_METRIC_UNITS[name],
        sample_size=sample_size,
        available=available,
        warning=None if available else (warning or INSUFFICIENT_DATA),
    )


def _chat_ids_for_company(db: Session, company: str) -> set[str]:
    rows = db.scalars(
        select(models.Chat.id).where(models.Chat.company_name == company)
    ).all()
    return set(rows)


def _chat_ids_for_job_title(db: Session, job_title: str) -> set[str]:
    rows = db.scalars(
        select(models.Chat.id).where(models.Chat.job_title == job_title)
    ).all()
    return set(rows)


def _chat_ids_for_score_band(db: Session, band: str) -> set[str]:
    matching: set[str] = set()
    for row in db.scalars(select(models.FitReport)).all():
        if not row.summary:
            continue
        try:
            payload = json.loads(row.summary)
        except (ValueError, TypeError):
            continue
        if payload.get("score_band") == band and row.chat_id:
            matching.add(row.chat_id)
    return matching


def _apply_filters(
    db: Session,
    stmt: Select,
    filters: DashboardFilter | None,
) -> Select:
    if filters is None:
        return stmt

    if filters.date_from is not None:
        stmt = stmt.where(models.EvaluationMetricRecord.created_at >= filters.date_from)
    if filters.date_to is not None:
        stmt = stmt.where(models.EvaluationMetricRecord.created_at <= filters.date_to)
    if filters.status is not None:
        stmt = stmt.where(models.EvaluationMetricRecord.status == filters.status)
    if filters.stage is not None:
        stmt = stmt.where(models.EvaluationMetricRecord.stage == filters.stage)

    chat_id_sets: list[set[str]] = []
    if filters.company is not None:
        chat_id_sets.append(_chat_ids_for_company(db, filters.company))
    if filters.job_title is not None:
        chat_id_sets.append(_chat_ids_for_job_title(db, filters.job_title))
    if filters.score_band is not None:
        chat_id_sets.append(_chat_ids_for_score_band(db, filters.score_band))

    if chat_id_sets:
        allowed = set.intersection(*chat_id_sets) if len(chat_id_sets) > 1 else chat_id_sets[0]
        stmt = stmt.where(models.EvaluationMetricRecord.chat_id.in_(allowed or {"__none__"}))

    return stmt


def _load_metrics(
    db: Session,
    filters: DashboardFilter | None,
) -> list[models.EvaluationMetricRecord]:
    stmt = select(models.EvaluationMetricRecord).order_by(
        models.EvaluationMetricRecord.created_at,
        models.EvaluationMetricRecord.id,
    )
    stmt = _apply_filters(db, stmt, filters)
    return list(db.scalars(stmt).all())


def _by_metric_name(
    rows: list[models.EvaluationMetricRecord], name: str
) -> list[models.EvaluationMetricRecord]:
    return [row for row in rows if row.metric_name == name]


def _by_stage(
    rows: list[models.EvaluationMetricRecord], stage: str
) -> list[models.EvaluationMetricRecord]:
    return [row for row in rows if row.stage == stage]


def _success_rate(rows: list[models.EvaluationMetricRecord]) -> tuple[float | None, int]:
    if not rows:
        return None, 0
    success = sum(1 for row in rows if row.status == "success")
    return 100.0 * success / len(rows), len(rows)


def aggregate_quality_metrics(
    db: Session,
    filters: DashboardFilter | None = None,
) -> QualityMetricSet:
    rows = _load_metrics(db, filters)
    claim_rows = list(db.scalars(select(models.ClaimRiskRecord)).all())

    # 1. JD parsing accuracy
    jd_rows = _by_metric_name(rows, "job_description_extraction")
    jd_value, jd_n = _success_rate(jd_rows)

    # 2. Profile extraction accuracy (profile is persisted under the "resume" kind)
    profile_rows = _by_metric_name(rows, "resume_extraction") + _by_metric_name(
        rows, "profile_extraction"
    )
    profile_value, profile_n = _success_rate(profile_rows)

    # 3. Fit score consistency: chats with repeated identical scores
    fit_rows = _by_stage(rows, "fit_analysis")
    by_chat: dict[str, list[float]] = {}
    for row in fit_rows:
        if row.chat_id and row.metric_value is not None:
            by_chat.setdefault(row.chat_id, []).append(row.metric_value)
    repeat_chats = {cid: vals for cid, vals in by_chat.items() if len(vals) >= 2}
    if repeat_chats:
        consistent = sum(1 for vals in repeat_chats.values() if max(vals) == min(vals))
        fit_consistency = 100.0 * consistent / len(repeat_chats)
        fit_n = len(repeat_chats)
    else:
        fit_consistency, fit_n = None, 0

    # 4 & 5. Claim rates from claim_risks
    total_claims = len(claim_rows)
    if total_claims:
        high = sum(1 for row in claim_rows if row.risk_level == "high")
        medium = sum(1 for row in claim_rows if row.risk_level == "medium")
        unsupported_rate = 100.0 * (high + medium) / total_claims
        hallucination_rate = 100.0 * high / total_claims
    else:
        unsupported_rate, hallucination_rate = None, None

    # 6. Resume compile success rate
    resume_compile = _by_metric_name(rows, "resume_compile")
    resume_compile_value, resume_compile_n = _success_rate(resume_compile)

    # 7. Cover letter compile success rate
    cl_compile = _by_metric_name(rows, "cover_letter_compile")
    cl_compile_value, cl_compile_n = _success_rate(cl_compile)

    # 8. One-page success rate (compile attempts that produced a PDF)
    pdf_rows: list[bool] = []
    for row in _by_stage(rows, "latex_rendering"):
        if not row.payload_json:
            continue
        try:
            payload = json.loads(row.payload_json)
        except ValueError:
            continue
        page_count = payload.get("page_count")
        if page_count is not None:
            pdf_rows.append(page_count == 1)
    one_page_value = 100.0 * sum(pdf_rows) / len(pdf_rows) if pdf_rows else None
    one_page_n = len(pdf_rows)

    # 9. ATS keyword coverage (average required coverage from resume_generation payloads)
    ats_values: list[float] = []
    for row in _by_stage(rows, "resume_generation"):
        if not row.payload_json:
            continue
        try:
            payload = json.loads(row.payload_json)
        except ValueError:
            continue
        coverage = payload.get("ats_required_coverage_percent")
        if coverage is not None:
            ats_values.append(float(coverage))
    ats_value = sum(ats_values) / len(ats_values) if ats_values else None

    # 10. Project selection relevance (average relevance score from persisted résumés)
    relevance_values: list[float] = []
    for resume_row in db.scalars(select(models.ResumeContentRecord)).all():
        try:
            payload = json.loads(resume_row.payload_json)
        except ValueError:
            continue
        for project in payload.get("projects", []):
            score = project.get("relevance_score")
            if score is not None:
                relevance_values.append(float(score))
    relevance_value = (
        sum(relevance_values) / len(relevance_values) if relevance_values else None
    )

    # 11. User edit rate (edits / generated artifacts)
    edit_rows = _by_stage(rows, "user_json_edit")
    generated_artifacts = len(db.scalars(select(models.ResumeContentRecord)).all()) + len(
        db.scalars(select(models.CoverLetterContentRecord)).all()
    )
    user_edit_value = (
        len(edit_rows) / generated_artifacts if generated_artifacts else None
    )
    user_edit_n = generated_artifacts

    # 12. Time to generate application package (avg duration)
    package_rows = [
        row.duration_ms
        for row in _by_stage(rows, "full_application_package")
        if row.duration_ms is not None
    ]
    package_time = sum(package_rows) / len(package_rows) if package_rows else None

    # 13. Validation warning frequency (warnings / validation runs)
    validation_rows = _by_stage(rows, "validation_run")
    if validation_rows:
        total_warnings = sum(row.warning_count for row in validation_rows)
        validation_freq = total_warnings / len(validation_rows)
        validation_n = len(validation_rows)
    else:
        validation_freq, validation_n = None, 0

    # 14. LaTeX compile error frequency (errors / attempts)
    compile_rows = _by_stage(rows, "latex_rendering")
    if compile_rows:
        errors = sum(1 for row in compile_rows if row.status == "failed")
        latex_error_freq = errors / len(compile_rows)
        latex_n = len(compile_rows)
    else:
        latex_error_freq, latex_n = None, 0

    # 15. Cross-document consistency score (100 - mismatch rate over generation events)
    gen_rows = _by_stage(rows, "resume_generation") + _by_stage(
        rows, "cover_letter_generation"
    )
    if gen_rows:
        mismatches = sum(
            1
            for row in gen_rows
            if row.unsupported_claim_count > 0 or row.validation_error_count > 0
        )
        cross_doc = 100.0 * (1 - mismatches / len(gen_rows))
        cross_n = len(gen_rows)
    else:
        cross_doc, cross_n = None, 0

    values = {
        "jd_parsing_accuracy": _metric("jd_parsing_accuracy", jd_value, jd_n),
        "profile_extraction_accuracy": _metric(
            "profile_extraction_accuracy", profile_value, profile_n
        ),
        "fit_score_consistency": _metric("fit_score_consistency", fit_consistency, fit_n),
        "unsupported_claim_rate": _metric(
            "unsupported_claim_rate", unsupported_rate, total_claims
        ),
        "hallucination_rate": _metric("hallucination_rate", hallucination_rate, total_claims),
        "resume_compile_success_rate": _metric(
            "resume_compile_success_rate", resume_compile_value, resume_compile_n
        ),
        "cover_letter_compile_success_rate": _metric(
            "cover_letter_compile_success_rate", cl_compile_value, cl_compile_n
        ),
        "one_page_success_rate": _metric(
            "one_page_success_rate", one_page_value, one_page_n
        ),
        "ats_keyword_coverage": _metric(
            "ats_keyword_coverage", ats_value, len(ats_values)
        ),
        "project_selection_relevance": _metric(
            "project_selection_relevance", relevance_value, len(relevance_values)
        ),
        "user_edit_rate": _metric("user_edit_rate", user_edit_value, user_edit_n),
        "time_to_generate_application_package": _metric(
            "time_to_generate_application_package", package_time, len(package_rows)
        ),
        "validation_warning_frequency": _metric(
            "validation_warning_frequency", validation_freq, validation_n
        ),
        "latex_compile_error_frequency": _metric(
            "latex_compile_error_frequency", latex_error_freq, latex_n
        ),
        "cross_document_consistency_score": _metric(
            "cross_document_consistency_score", cross_doc, cross_n
        ),
    }
    return QualityMetricSet(**values)


def aggregate_metric_summaries(
    db: Session,
    filters: DashboardFilter | None = None,
) -> list[MetricSummary]:
    rows = _load_metrics(db, filters)
    grouped: dict[str, list[models.EvaluationMetricRecord]] = {}
    for row in rows:
        grouped.setdefault(row.metric_name, []).append(row)

    summaries: list[MetricSummary] = []
    for metric_name in sorted(grouped.keys()):
        group = grouped[metric_name]
        numeric = [row.metric_value for row in group if row.metric_value is not None]
        value = sum(numeric) / len(numeric) if numeric else None
        summaries.append(
            MetricSummary(
                metric_name=metric_name,
                stage=group[0].stage,
                count=len(group),
                value=round(value, 4) if value is not None else None,
                unit=group[0].metric_unit,
                success_count=sum(1 for row in group if row.status == "success"),
                warning_count=sum(1 for row in group if row.status == "warning"),
                failed_count=sum(1 for row in group if row.status == "failed"),
            )
        )
    return summaries


def quality_metric_warnings(metric_set: QualityMetricSet) -> list[str]:
    warnings: list[str] = []
    for name in QUALITY_METRIC_NAMES:
        metric = getattr(metric_set, name)
        if not metric.available and metric.warning:
            warnings.append(f"{name}: {metric.warning}")
    return warnings
