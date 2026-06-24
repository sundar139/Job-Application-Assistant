import json

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.api.routes.metrics import build_filter
from app.db import models
from app.db.session import get_db
from app.models.claim_risk import ClaimRisk
from app.models.dashboard import (
    DashboardFilter,
    DashboardSnapshot,
    RegressionLogSummary,
)
from app.models.evidence_trace import EvidenceTrace
from app.models.metrics import QualityMetricSet
from app.models.resume import ResumeContent
from app.services.chat_service import get_chat
from app.services.dashboard.dashboard_snapshot_service import build_dashboard_snapshot
from app.services.dashboard.regression_log_parser import parse_regression_log
from app.services.metrics.dashboard_service import build_quality_metrics
from app.services.resume_generation_service import get_latest_resume_content
from app.services.validation.claim_risk_detector import detect_resume_claim_risks
from app.services.validation.evidence_trace_service import (
    build_resume_evidence_traces,
    list_evidence_traces,
    persist_evidence_traces,
)
from app.validators.claim_risk_validation import (
    list_claim_risks,
    persist_claim_risks,
)

router = APIRouter(prefix="/api", tags=["dashboard"])

_SNAPSHOT_CAP = 100


def _corpus_from_resume(resume_content: ResumeContent) -> list[str]:
    corpus: list[str] = []
    for project in resume_content.projects:
        corpus.append(project.name)
        corpus.extend(project.tech_stack)
        for evidence in project.evidence_sources:
            corpus.append(evidence.source_value)
    for entry in resume_content.experience:
        corpus.append(f"{entry.title} {entry.company}")
        for evidence in entry.evidence_sources:
            corpus.append(evidence.source_value)
    for evidence in resume_content.source_trace:
        corpus.append(evidence.source_value)
    return [item for item in corpus if item and item.strip()]


@router.get("/dashboard/summary", response_model=DashboardSnapshot)
def dashboard_summary(
    filters: DashboardFilter = Depends(build_filter),
    db: Session = Depends(get_db),
) -> DashboardSnapshot:
    claim_risks = list_claim_risks(db)[:_SNAPSHOT_CAP]
    evidence_traces = list_evidence_traces(db)[:_SNAPSHOT_CAP]
    regression_summary = parse_regression_log()
    return build_dashboard_snapshot(
        db,
        filters,
        claim_risks=claim_risks,
        evidence_traces=evidence_traces,
        regression_summary=regression_summary,
    )


@router.get("/dashboard/quality", response_model=QualityMetricSet)
def dashboard_quality(
    filters: DashboardFilter = Depends(build_filter),
    db: Session = Depends(get_db),
) -> QualityMetricSet:
    return build_quality_metrics(db, filters)


@router.get("/dashboard/claim-risks", response_model=list[ClaimRisk])
def dashboard_claim_risks(
    risk_level: str | None = Query(default=None, pattern="^(low|medium|high)$"),
    db: Session = Depends(get_db),
) -> list[ClaimRisk]:
    return list_claim_risks(db, risk_level=risk_level)


@router.get("/chats/{chat_id}/claim-risks", response_model=list[ClaimRisk])
def chat_claim_risks(
    chat_id: str,
    db: Session = Depends(get_db),
) -> list[ClaimRisk]:
    if get_chat(db, chat_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    resume_content = get_latest_resume_content(db, chat_id)
    if resume_content is None:
        return []
    risks = detect_resume_claim_risks(
        resume_content,
        sources=_corpus_from_resume(resume_content),
        chat_id=chat_id,
    )
    db.execute(delete(models.ClaimRiskRecord).where(models.ClaimRiskRecord.chat_id == chat_id))
    db.commit()
    persist_claim_risks(db, chat_id, risks)
    return risks


@router.get("/chats/{chat_id}/evidence-traces", response_model=list[EvidenceTrace])
def chat_evidence_traces(
    chat_id: str,
    field_path: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[EvidenceTrace]:
    if get_chat(db, chat_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    resume_content = get_latest_resume_content(db, chat_id)
    if resume_content is None:
        return []
    report = build_resume_evidence_traces(resume_content, chat_id=chat_id)
    db.execute(
        delete(models.EvidenceTraceRecord).where(models.EvidenceTraceRecord.chat_id == chat_id)
    )
    db.commit()
    persist_evidence_traces(db, chat_id, report.traces)
    if field_path is not None:
        return [trace for trace in report.traces if trace.field_path == field_path]
    return report.traces


@router.get("/artifacts/{artifact_id}/evidence-traces", response_model=list[EvidenceTrace])
def artifact_evidence_traces(
    artifact_id: str,
    db: Session = Depends(get_db),
) -> list[EvidenceTrace]:
    row = db.get(models.ResumeContentRecord, artifact_id)
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Artifact not found"
        )
    resume_content = ResumeContent.model_validate(json.loads(row.payload_json))
    report = build_resume_evidence_traces(
        resume_content, chat_id=row.chat_id, artifact_id=artifact_id
    )
    return report.traces


@router.get("/dashboard/regression-log", response_model=RegressionLogSummary)
def dashboard_regression_log() -> RegressionLogSummary:
    return parse_regression_log()
