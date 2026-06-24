import json
from pathlib import Path

from app.core.paths import get_backend_root
from app.models.claim_risk import ClaimRisk
from app.models.dashboard import DashboardSnapshot
from app.models.evidence_trace import EvidenceTrace
from app.models.metrics import EvaluationMetric, MetricSummary


def validate_evaluation_metric(metric: EvaluationMetric) -> EvaluationMetric:
    return EvaluationMetric.model_validate(metric.model_dump())


def get_metrics_schema_dir() -> Path:
    repo_root = get_backend_root().parent
    schema_dir = repo_root / "schemas"
    schema_dir.mkdir(parents=True, exist_ok=True)
    return schema_dir


def export_metrics_schemas() -> dict[str, Path]:
    schema_dir = get_metrics_schema_dir()
    schema_map = {
        "evaluation_metric.schema.json": EvaluationMetric.model_json_schema(),
        "dashboard_snapshot.schema.json": DashboardSnapshot.model_json_schema(),
        "claim_risk.schema.json": ClaimRisk.model_json_schema(),
        "evidence_trace.schema.json": EvidenceTrace.model_json_schema(),
        "metric_summary.schema.json": MetricSummary.model_json_schema(),
    }

    destinations: dict[str, Path] = {}
    for filename, schema in schema_map.items():
        destination = schema_dir / filename
        destination.write_text(json.dumps(schema, indent=2), encoding="utf-8")
        destinations[filename] = destination

    return destinations
