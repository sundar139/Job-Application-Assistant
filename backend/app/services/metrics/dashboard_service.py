import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.models.dashboard import (
    ApplicationHistory,
    ApplicationHistoryItem,
    DashboardFilter,
    ScoreBandCount,
)
from app.models.metrics import MetricSummary, QualityMetricSet
from app.services.metrics.metrics_aggregator import (
    aggregate_metric_summaries,
    aggregate_quality_metrics,
)


def build_quality_metrics(
    db: Session,
    filters: DashboardFilter | None = None,
) -> QualityMetricSet:
    return aggregate_quality_metrics(db, filters)


def build_metric_summaries(
    db: Session,
    filters: DashboardFilter | None = None,
) -> list[MetricSummary]:
    return aggregate_metric_summaries(db, filters)


def _latest_fit_for_chat(db: Session, chat_id: str) -> tuple[float | None, str | None]:
    rows = db.scalars(
        select(models.FitReport)
        .where(models.FitReport.chat_id == chat_id)
        .order_by(models.FitReport.created_at.desc())
    ).all()
    for row in rows:
        if not row.summary:
            continue
        try:
            payload = json.loads(row.summary)
        except ValueError:
            continue
        return payload.get("overall_score"), payload.get("score_band")
    return None, None


def _generated_artifact_count(db: Session, chat_id: str) -> int:
    resume = len(
        db.scalars(
            select(models.ResumeContentRecord).where(
                models.ResumeContentRecord.chat_id == chat_id
            )
        ).all()
    )
    cover = len(
        db.scalars(
            select(models.CoverLetterContentRecord).where(
                models.CoverLetterContentRecord.chat_id == chat_id
            )
        ).all()
    )
    rendered = len(
        db.scalars(
            select(models.GeneratedArtifact).where(
                models.GeneratedArtifact.chat_id == chat_id
            )
        ).all()
    )
    return resume + cover + rendered


def build_application_history(
    db: Session,
    filters: DashboardFilter | None = None,
) -> ApplicationHistory:
    stmt = select(models.Chat).order_by(models.Chat.created_at)
    if filters is not None:
        if filters.company is not None:
            stmt = stmt.where(models.Chat.company_name == filters.company)
        if filters.job_title is not None:
            stmt = stmt.where(models.Chat.job_title == filters.job_title)

    chats = list(db.scalars(stmt).all())
    items: list[ApplicationHistoryItem] = []
    status_counts: dict[str, int] = {}
    band_counts: dict[str, int] = {}

    for chat in chats:
        score, band = _latest_fit_for_chat(db, chat.id)
        if filters is not None and filters.score_band is not None and band != filters.score_band:
            continue
        status_counts[chat.status] = status_counts.get(chat.status, 0) + 1
        if band:
            band_counts[band] = band_counts.get(band, 0) + 1
        items.append(
            ApplicationHistoryItem(
                chat_id=chat.id,
                company=chat.company_name,
                job_title=chat.job_title,
                status=chat.status,
                overall_score=score,
                score_band=band,
                generated_artifact_count=_generated_artifact_count(db, chat.id),
                created_at=chat.created_at,
            )
        )

    total_applications = len(
        db.scalars(select(models.Application)).all()
    )

    return ApplicationHistory(
        total_chats=len(items),
        total_applications=total_applications,
        status_counts=status_counts,
        score_band_counts=[
            ScoreBandCount(score_band=band, count=count)
            for band, count in sorted(band_counts.items())
        ],
        items=items,
    )
