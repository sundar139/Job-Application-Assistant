import json

from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db import models
from app.models.fit import FitAnalysisRequest, FitAnalysisResponse, FitReport
from app.services.chat_service import get_chat
from app.services.metrics import pipeline_metrics
from app.services.scoring.fit_scorer import score_fit_report
from app.services.scoring.gap_analyzer import analyze_fit_gaps, build_low_fit_action_plan
from app.services.scoring.recommendation_engine import build_recommendation_decision


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        key = value.strip().lower()
        if key and key not in seen:
            seen.add(key)
            result.append(value)
    return result


def _persist_fit_report(db: Session, *, chat_id: str, report: FitReport) -> models.FitReport:
    row = models.FitReport(
        chat_id=chat_id,
        summary=json.dumps(report.model_dump(), ensure_ascii=False),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def _persist_selected_projects(
    db: Session,
    *,
    chat_id: str,
    fit_report_id: str,
    report: FitReport,
) -> None:
    db.execute(
        delete(models.SelectedProject).where(
            models.SelectedProject.chat_id == chat_id,
            models.SelectedProject.fit_report_id == fit_report_id,
        )
    )
    for project in report.top_project_candidates:
        db.add(
            models.SelectedProject(
                chat_id=chat_id,
                fit_report_id=fit_report_id,
                title=project.project_name,
                rationale=project.ranking_reason,
            )
        )
    db.commit()


def run_fit_analysis(db: Session, payload: FitAnalysisRequest) -> FitAnalysisResponse:
    if not payload.chat_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="chat_id is required to persist fit analysis",
        )
    if get_chat(db, payload.chat_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    if payload.job_description is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="job_description is required",
        )
    if payload.profile is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="profile is required",
        )

    base_report = score_fit_report(
        jd=payload.job_description,
        profile=payload.profile,
        projects=payload.projects,
        experience=payload.experience,
        chat_id=payload.chat_id,
    )

    gap_analysis = analyze_fit_gaps(base_report)
    recommendation = build_recommendation_decision(base_report, gap_analysis)
    action_plan_entries = build_low_fit_action_plan(gap_analysis)
    action_items = [action for entry in action_plan_entries for action in entry.actions]
    if not action_items:
        action_items = base_report.action_plan

    enriched_report = base_report.model_copy(
        update={
            "critical_gaps": gap_analysis.critical_gaps,
            "timeline_estimate": gap_analysis.timeline_estimate,
            "action_plan": action_items,
            "score_band": recommendation.score_band,
            "recommendation": recommendation.recommendation,
            "resume_generation_allowed": recommendation.resume_generation_allowed,
            "cover_letter_generation_allowed": recommendation.cover_letter_generation_allowed,
            "warnings": _dedupe(base_report.warnings + recommendation.risk_notes),
        }
    )

    db_row = _persist_fit_report(db, chat_id=payload.chat_id, report=enriched_report)
    report_with_id = enriched_report.model_copy(update={"id": db_row.id})
    _persist_selected_projects(
        db,
        chat_id=payload.chat_id,
        fit_report_id=db_row.id,
        report=report_with_id,
    )
    pipeline_metrics.record_fit_analysis(db, chat_id=payload.chat_id, report=report_with_id)
    return FitAnalysisResponse(report=report_with_id)


def get_persisted_fit_report(db: Session, fit_report_id: str) -> FitReport | None:
    row = db.get(models.FitReport, fit_report_id)
    if row is None or not row.summary:
        return None
    payload = json.loads(row.summary)
    return FitReport.model_validate(payload)


def list_persisted_fit_reports(db: Session, chat_id: str) -> list[FitReport]:
    stmt = select(models.FitReport).where(models.FitReport.chat_id == chat_id)
    rows = list(db.scalars(stmt).all())
    reports: list[FitReport] = []
    for row in rows:
        if row.summary:
            payload = json.loads(row.summary)
            reports.append(FitReport.model_validate(payload))
    return reports