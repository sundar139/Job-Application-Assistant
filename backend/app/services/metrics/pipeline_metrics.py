"""Pipeline instrumentation helpers.

These wrap the low-level metrics logger with stage-specific convenience functions
that existing backend services can call. All helpers are defensive: they never
raise, so a metrics failure cannot break the main pipeline.
"""

import logging
from typing import Any

from sqlalchemy.orm import Session

from app.services.metrics import metrics_logger

logger = logging.getLogger(__name__)


def _validation_counts(validation_result: Any) -> tuple[int, int, int]:
    """Return (warning_count, unsupported_claim_count, validation_error_count)."""
    if validation_result is None:
        return 0, 0, 0
    checks = getattr(validation_result, "checks", []) or []
    warnings = getattr(validation_result, "warnings", []) or []
    failed = [item for item in checks if getattr(item, "status", None) == "fail"]
    warning_checks = [item for item in checks if getattr(item, "status", None) == "warning"]
    unsupported = [
        item
        for item in failed
        if "unsupported" in (getattr(item, "check_id", "") or "")
        or "fabricat" in (getattr(item, "check_id", "") or "")
        or "no_fake" in (getattr(item, "check_id", "") or "")
    ]
    warning_count = len(warning_checks) + len(warnings)
    return warning_count, len(unsupported), len(failed)


def record_stage(
    db: Session,
    *,
    stage: str,
    metric_name: str,
    metric_unit: str = "count",
    status: str = "success",
    metric_value: float | None = None,
    chat_id: str | None = None,
    duration_ms: float | None = None,
    warning_count: int = 0,
    unsupported_claim_count: int = 0,
    validation_error_count: int = 0,
    payload: dict | None = None,
) -> str | None:
    """Log a stage metric. Returns a warning string if logging failed, else None."""
    result = metrics_logger.log_metric(
        db,
        stage=stage,
        metric_name=metric_name,
        metric_unit=metric_unit,
        status=status,
        metric_value=metric_value,
        chat_id=chat_id,
        duration_ms=duration_ms,
        warning_count=warning_count,
        unsupported_claim_count=unsupported_claim_count,
        validation_error_count=validation_error_count,
        payload=payload,
    )
    if result is None:
        return f"Metrics logging failed for stage {stage}"
    return None


def record_extraction(
    db: Session,
    *,
    chat_id: str | None,
    extraction_kind: str,
    status: str = "success",
) -> str | None:
    return record_stage(
        db,
        stage="structured_extraction",
        metric_name=f"{extraction_kind}_extraction",
        metric_unit="bool",
        status=status,
        metric_value=1.0 if status == "success" else 0.0,
        chat_id=chat_id,
        payload={"extraction_kind": extraction_kind},
    )


def record_fit_analysis(db: Session, *, chat_id: str | None, report: Any) -> str | None:
    return record_stage(
        db,
        stage="fit_analysis",
        metric_name="fit_score",
        metric_unit="score",
        status="success",
        metric_value=float(getattr(report, "overall_score", 0.0)),
        chat_id=chat_id,
        payload={
            "overall_score": getattr(report, "overall_score", None),
            "score_band": getattr(report, "score_band", None),
        },
    )


def record_resume_generation(
    db: Session,
    *,
    chat_id: str | None,
    resume_content: Any,
    blocked: bool = False,
) -> str | None:
    if blocked or resume_content is None:
        return record_stage(
            db,
            stage="resume_generation",
            metric_name="resume_generation",
            metric_unit="bool",
            status="blocked",
            metric_value=0.0,
            chat_id=chat_id,
        )
    validation = getattr(resume_content, "validation_result", None)
    warning_count, unsupported, errors = _validation_counts(validation)
    ats = getattr(resume_content, "ats_report", None)
    coverage = getattr(ats, "required_keyword_coverage_percent", None) if ats else None
    return record_stage(
        db,
        stage="resume_generation",
        metric_name="resume_generation",
        metric_unit="bool",
        status="warning" if (warning_count or errors) else "success",
        metric_value=1.0,
        chat_id=chat_id,
        warning_count=warning_count,
        unsupported_claim_count=unsupported,
        validation_error_count=errors,
        payload={"ats_required_coverage_percent": coverage},
    )


def record_cover_letter_generation(
    db: Session,
    *,
    chat_id: str | None,
    cover_letter_content: Any,
    blocked: bool = False,
) -> str | None:
    if blocked or cover_letter_content is None:
        return record_stage(
            db,
            stage="cover_letter_generation",
            metric_name="cover_letter_generation",
            metric_unit="bool",
            status="blocked",
            metric_value=0.0,
            chat_id=chat_id,
        )
    validation = getattr(cover_letter_content, "validation_result", None)
    warning_count, unsupported, errors = _validation_counts(validation)
    return record_stage(
        db,
        stage="cover_letter_generation",
        metric_name="cover_letter_generation",
        metric_unit="bool",
        status="warning" if (warning_count or errors) else "success",
        metric_value=1.0,
        chat_id=chat_id,
        warning_count=warning_count,
        unsupported_claim_count=unsupported,
        validation_error_count=errors,
    )


def record_rendering(
    db: Session,
    *,
    chat_id: str | None,
    artifact_type: str,
    success: bool,
    page_count: int | None = None,
    error_count: int = 0,
) -> str | None:
    result = metrics_logger.log_compile_result(
        db,
        artifact_type=artifact_type,
        success=success,
        chat_id=chat_id,
        page_count=page_count,
        error_count=error_count,
    )
    if result is None:
        return f"Metrics logging failed for {artifact_type} rendering"
    return None


def record_strategy_generation(
    db: Session,
    *,
    chat_id: str | None,
    strategy_package: Any,
    blocked: bool = False,
) -> str | None:
    if blocked or strategy_package is None:
        return record_stage(
            db,
            stage="strategy_generation",
            metric_name="strategy_generation",
            metric_unit="bool",
            status="blocked",
            metric_value=0.0,
            chat_id=chat_id,
        )
    warnings = getattr(strategy_package, "warnings", []) or []
    return record_stage(
        db,
        stage="strategy_generation",
        metric_name="strategy_generation",
        metric_unit="bool",
        status="warning" if warnings else "success",
        metric_value=1.0,
        chat_id=chat_id,
        warning_count=len(warnings),
        payload={"email_count": len(getattr(strategy_package, "emails", []) or [])},
    )
