import json
from pathlib import Path

from app.core.paths import get_backend_root
from app.models.fit import FitReport, ProjectRelevanceScore


def validate_fit_report(report: FitReport) -> FitReport:
    return FitReport.model_validate(report.model_dump())


def get_scoring_schema_dir() -> Path:
    repo_root = get_backend_root().parent
    schema_dir = repo_root / "schemas"
    schema_dir.mkdir(parents=True, exist_ok=True)
    return schema_dir


def export_fit_schemas() -> dict[str, Path]:
    schema_dir = get_scoring_schema_dir()
    schema_map = {
        "fit_report.schema.json": FitReport.model_json_schema(),
        "project_relevance.schema.json": ProjectRelevanceScore.model_json_schema(),
    }

    destinations: dict[str, Path] = {}
    for filename, schema in schema_map.items():
        destination = schema_dir / filename
        destination.write_text(json.dumps(schema, indent=2), encoding="utf-8")
        destinations[filename] = destination

    return destinations
