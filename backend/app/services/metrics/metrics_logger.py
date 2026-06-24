"""Local metrics logging.

Every log function is defensive: a logging failure must never break the main
pipeline. On error the function rolls back the failed metric insert and returns
``None`` so callers can continue and surface a warning instead of crashing.
"""

import json
import logging
import time

from sqlalchemy.orm import Session

from app.db import models
from app.models.metrics import EvaluationMetric

logger = logging.getLogger(__name__)


def _to_model(row: models.EvaluationMetricRecord) -> EvaluationMetric:
    return EvaluationMetric(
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


def log_metric(
    db: Session,
    *,
    stage: str,
    metric_name: str,
    metric_unit: str,
    status: str = "success",
    metric_value: float | None = None,
    chat_id: str | None = None,
    application_id: str | None = None,
    duration_ms: float | None = None,
    warning_count: int = 0,
    unsupported_claim_count: int = 0,
    validation_error_count: int = 0,
    payload: dict | None = None,
) -> EvaluationMetric | None:
    """Persist a single metric row. Returns ``None`` on failure without raising."""
    try:
        payload_json = (
            json.dumps(payload, ensure_ascii=False) if payload is not None else None
        )
        row = models.EvaluationMetricRecord(
            chat_id=chat_id,
            application_id=application_id,
            stage=stage,
            metric_name=metric_name,
            metric_value=metric_value,
            metric_unit=metric_unit,
            status=status,
            duration_ms=duration_ms,
            warning_count=warning_count,
            unsupported_claim_count=unsupported_claim_count,
            validation_error_count=validation_error_count,
            payload_json=payload_json,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return _to_model(row)
    except Exception:  # noqa: BLE001 - logging must never break the pipeline
        logger.warning("Failed to log metric %s at stage %s", metric_name, stage, exc_info=True)
        try:
            db.rollback()
        except Exception:  # noqa: BLE001
            logger.warning("Metric logging rollback failed", exc_info=True)
        return None


def log_stage_start() -> float:
    """Return a monotonic start time for measuring stage duration."""
    return time.perf_counter()


def log_stage_end(
    db: Session,
    *,
    stage: str,
    start_time: float,
    metric_name: str | None = None,
    status: str = "success",
    chat_id: str | None = None,
    application_id: str | None = None,
    warning_count: int = 0,
    unsupported_claim_count: int = 0,
    validation_error_count: int = 0,
    payload: dict | None = None,
) -> EvaluationMetric | None:
    duration_ms = max(0.0, (time.perf_counter() - start_time) * 1000.0)
    return log_metric(
        db,
        stage=stage,
        metric_name=metric_name or f"{stage}_duration",
        metric_unit="ms",
        status=status,
        metric_value=duration_ms,
        chat_id=chat_id,
        application_id=application_id,
        duration_ms=duration_ms,
        warning_count=warning_count,
        unsupported_claim_count=unsupported_claim_count,
        validation_error_count=validation_error_count,
        payload=payload,
    )


def log_validation_summary(
    db: Session,
    *,
    stage: str = "validation_run",
    chat_id: str | None = None,
    application_id: str | None = None,
    warning_count: int = 0,
    unsupported_claim_count: int = 0,
    validation_error_count: int = 0,
    is_valid: bool = True,
) -> EvaluationMetric | None:
    return log_metric(
        db,
        stage=stage,
        metric_name="validation_summary",
        metric_unit="count",
        status="success" if is_valid else "warning",
        metric_value=float(warning_count),
        chat_id=chat_id,
        application_id=application_id,
        warning_count=warning_count,
        unsupported_claim_count=unsupported_claim_count,
        validation_error_count=validation_error_count,
        payload={
            "warning_count": warning_count,
            "unsupported_claim_count": unsupported_claim_count,
            "validation_error_count": validation_error_count,
        },
    )


def log_compile_result(
    db: Session,
    *,
    artifact_type: str,
    success: bool,
    chat_id: str | None = None,
    application_id: str | None = None,
    page_count: int | None = None,
    error_count: int = 0,
    duration_ms: float | None = None,
) -> EvaluationMetric | None:
    return log_metric(
        db,
        stage="latex_rendering",
        metric_name=f"{artifact_type}_compile",
        metric_unit="bool",
        status="success" if success else "failed",
        metric_value=1.0 if success else 0.0,
        chat_id=chat_id,
        application_id=application_id,
        duration_ms=duration_ms,
        validation_error_count=error_count,
        payload={
            "artifact_type": artifact_type,
            "success": success,
            "page_count": page_count,
            "error_count": error_count,
        },
    )


def log_user_edit(
    db: Session,
    *,
    chat_id: str | None = None,
    artifact_type: str = "resume_content",
    field_path: str | None = None,
) -> EvaluationMetric | None:
    # Store only the field path and artifact type, never the edited private content.
    return log_metric(
        db,
        stage="user_json_edit",
        metric_name="user_json_edit",
        metric_unit="count",
        status="success",
        metric_value=1.0,
        chat_id=chat_id,
        payload={"artifact_type": artifact_type, "field_path": field_path},
    )


def log_application_package_summary(
    db: Session,
    *,
    chat_id: str | None = None,
    application_id: str | None = None,
    duration_ms: float | None = None,
    warning_count: int = 0,
    unsupported_claim_count: int = 0,
    status: str = "success",
) -> EvaluationMetric | None:
    return log_metric(
        db,
        stage="full_application_package",
        metric_name="application_package_generation",
        metric_unit="ms",
        status=status,
        metric_value=duration_ms,
        chat_id=chat_id,
        application_id=application_id,
        duration_ms=duration_ms,
        warning_count=warning_count,
        unsupported_claim_count=unsupported_claim_count,
        payload={
            "warning_count": warning_count,
            "unsupported_claim_count": unsupported_claim_count,
        },
    )
