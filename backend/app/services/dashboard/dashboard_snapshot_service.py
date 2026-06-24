import json
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.db import models
from app.models.claim_risk import ClaimRisk
from app.models.dashboard import (
    DashboardFilter,
    DashboardSnapshot,
    RegressionLogSummary,
)
from app.models.evidence_trace import EvidenceTrace
from app.services.metrics.dashboard_service import (
    build_application_history,
    build_metric_summaries,
    build_quality_metrics,
)
from app.services.metrics.metrics_aggregator import quality_metric_warnings


def build_dashboard_snapshot(
    db: Session,
    filters: DashboardFilter | None = None,
    *,
    claim_risks: list[ClaimRisk] | None = None,
    evidence_traces: list[EvidenceTrace] | None = None,
    regression_summary: RegressionLogSummary | None = None,
    persist: bool = False,
) -> DashboardSnapshot:
    effective_filters = filters or DashboardFilter()
    quality_metrics = build_quality_metrics(db, filters)
    metric_summaries = build_metric_summaries(db, filters)
    application_history = build_application_history(db, filters)

    warnings = quality_metric_warnings(quality_metrics)
    if not metric_summaries:
        warnings.append("No metrics have been logged yet.")

    snapshot = DashboardSnapshot(
        generated_at=datetime.now(UTC),
        filters=effective_filters,
        metric_summaries=metric_summaries,
        quality_metrics=quality_metrics,
        claim_risks=claim_risks or [],
        evidence_traces=evidence_traces or [],
        application_history=application_history,
        regression_log_summary=regression_summary or RegressionLogSummary(),
        warnings=warnings,
    )

    if persist:
        db.add(
            models.DashboardSnapshotRecord(
                payload_json=json.dumps(snapshot.model_dump(mode="json"), ensure_ascii=False)
            )
        )
        db.commit()

    return snapshot
