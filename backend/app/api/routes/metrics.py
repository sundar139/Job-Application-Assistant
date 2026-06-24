from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.db.session import get_db
from app.models.dashboard import DashboardFilter
from app.models.metrics import (
    METRIC_STAGE_PATTERN,
    METRIC_STATUS_PATTERN,
    EvaluationMetric,
    MetricSummary,
)
from app.services.chat_service import get_chat
from app.services.metrics import metrics_logger
from app.services.metrics.dashboard_service import build_metric_summaries

router = APIRouter(prefix="/api", tags=["metrics"])


class MetricLogInput(BaseModel):
    stage: str = Field(pattern=METRIC_STAGE_PATTERN)
    metric_name: str = Field(min_length=1)
    metric_unit: str = Field(min_length=1)
    status: str = Field(default="success", pattern=METRIC_STATUS_PATTERN)
    metric_value: float | None = None
    chat_id: str | None = None
    application_id: str | None = None
    duration_ms: float | None = None
    warning_count: int = 0
    unsupported_claim_count: int = 0
    validation_error_count: int = 0

    model_config = ConfigDict(extra="forbid")


def build_filter(
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    company: str | None = Query(default=None),
    job_title: str | None = Query(default=None),
    score_band: str | None = Query(default=None),
    status: str | None = Query(default=None),
    stage: str | None = Query(default=None),
) -> DashboardFilter:
    return DashboardFilter(
        date_from=date_from,
        date_to=date_to,
        company=company,
        job_title=job_title,
        score_band=score_band,
        status=status,
        stage=stage,
    )


@router.post("/metrics", response_model=EvaluationMetric)
def log_metric_endpoint(
    payload: MetricLogInput,
    db: Session = Depends(get_db),
) -> EvaluationMetric:
    metric = metrics_logger.log_metric(
        db,
        stage=payload.stage,
        metric_name=payload.metric_name,
        metric_unit=payload.metric_unit,
        status=payload.status,
        metric_value=payload.metric_value,
        chat_id=payload.chat_id,
        application_id=payload.application_id,
        duration_ms=payload.duration_ms,
        warning_count=payload.warning_count,
        unsupported_claim_count=payload.unsupported_claim_count,
        validation_error_count=payload.validation_error_count,
    )
    if metric is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to log metric",
        )
    return metric


@router.get("/chats/{chat_id}/metrics", response_model=list[EvaluationMetric])
def list_chat_metrics(
    chat_id: str,
    db: Session = Depends(get_db),
) -> list[EvaluationMetric]:
    if get_chat(db, chat_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    rows = db.scalars(
        select(models.EvaluationMetricRecord)
        .where(models.EvaluationMetricRecord.chat_id == chat_id)
        .order_by(models.EvaluationMetricRecord.created_at)
    ).all()
    return [
        EvaluationMetric(
            id=row.id,
            chat_id=row.chat_id,
            application_id=row.application_id,
            stage=row.stage,
            metric_name=row.metric_name,
            metric_value=row.metric_value,
            metric_unit=row.metric_unit,
            status=row.status,
            duration_ms=row.duration_ms,
            warning_count=row.warning_count,
            unsupported_claim_count=row.unsupported_claim_count,
            validation_error_count=row.validation_error_count,
            payload_json=row.payload_json,
            created_at=row.created_at,
        )
        for row in rows
    ]


@router.get("/metrics/summary", response_model=list[MetricSummary])
def metrics_summary(
    filters: DashboardFilter = Depends(build_filter),
    db: Session = Depends(get_db),
) -> list[MetricSummary]:
    return build_metric_summaries(db, filters)
