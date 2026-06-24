import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.models.claim_risk import ClaimRisk
from app.models.dashboard import DashboardSnapshot
from app.models.evidence_trace import MAX_EVIDENCE_EXCERPT_CHARS, EvidenceTraceSource
from app.models.metrics import (
    QUALITY_METRIC_NAMES,
    EvaluationMetric,
    empty_quality_metric_set,
)
from app.validators.metrics_validation import export_metrics_schemas


def _metric(**overrides) -> EvaluationMetric:
    defaults = dict(
        chat_id="chat-1",
        stage="resume_generation",
        metric_name="resume_compile_success",
        metric_value=1.0,
        metric_unit="bool",
        status="success",
        warning_count=0,
        unsupported_claim_count=0,
        validation_error_count=0,
        created_at=datetime.now(UTC),
    )
    defaults.update(overrides)
    return EvaluationMetric(**defaults)


def test_valid_metric_passes() -> None:
    metric = _metric()
    assert metric.stage == "resume_generation"
    assert metric.status == "success"


def test_invalid_stage_fails() -> None:
    with pytest.raises(ValidationError):
        _metric(stage="not_a_stage")


def test_invalid_status_fails() -> None:
    with pytest.raises(ValidationError):
        _metric(status="ok")


def test_claim_risk_level_validation() -> None:
    risk = ClaimRisk(
        claim_text="Delivered 32% latency reduction.",
        risk_level="high",
        reason="Metric not present in any source.",
        recommended_fix="Remove the unsupported metric.",
        artifact_type="resume_bullet",
    )
    assert risk.risk_level == "high"
    with pytest.raises(ValidationError):
        ClaimRisk(
            claim_text="x",
            risk_level="critical",
            reason="y",
            artifact_type="resume_bullet",
        )


def test_evidence_excerpt_is_capped() -> None:
    with pytest.raises(ValidationError):
        EvidenceTraceSource(evidence_text="x" * (MAX_EVIDENCE_EXCERPT_CHARS + 1))


def test_dashboard_snapshot_includes_all_fifteen_metrics() -> None:
    snapshot = DashboardSnapshot(
        generated_at=datetime.now(UTC),
        quality_metrics=empty_quality_metric_set(),
    )
    names = {metric.name for metric in snapshot.quality_metrics.as_list()}
    assert names == set(QUALITY_METRIC_NAMES)
    assert len(names) == 15


def test_schema_files_are_valid_json() -> None:
    export_map = export_metrics_schemas()
    expected = {
        "evaluation_metric.schema.json",
        "dashboard_snapshot.schema.json",
        "claim_risk.schema.json",
        "evidence_trace.schema.json",
        "metric_summary.schema.json",
    }
    assert expected.issubset(set(export_map.keys()))
    for path in export_map.values():
        assert isinstance(path, Path)
        loaded = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
