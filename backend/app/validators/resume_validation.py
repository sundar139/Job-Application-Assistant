import json
from pathlib import Path

from app.core.paths import get_backend_root
from app.models.resume import (
    AtsKeywordCoverageReport,
    ResumeContent,
    ResumeValidationResult,
)


def validate_resume_content(content: ResumeContent) -> ResumeContent:
    return ResumeContent.model_validate(content.model_dump())


def get_resume_schema_dir() -> Path:
    repo_root = get_backend_root().parent
    schema_dir = repo_root / "schemas"
    schema_dir.mkdir(parents=True, exist_ok=True)
    return schema_dir


def export_resume_schemas() -> dict[str, Path]:
    schema_dir = get_resume_schema_dir()
    schema_map = {
        "resume_content.schema.json": ResumeContent.model_json_schema(),
        "resume_validation.schema.json": ResumeValidationResult.model_json_schema(),
        "ats_report.schema.json": AtsKeywordCoverageReport.model_json_schema(),
    }

    destinations: dict[str, Path] = {}
    for filename, schema in schema_map.items():
        destination = schema_dir / filename
        destination.write_text(json.dumps(schema, indent=2), encoding="utf-8")
        destinations[filename] = destination

    return destinations