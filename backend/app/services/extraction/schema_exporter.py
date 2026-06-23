import json
from pathlib import Path

from app.core.paths import get_backend_root
from app.models.experience import ExperienceRoleExtraction
from app.models.extraction import CombinedExtractionPayload
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction


def get_schema_dir() -> Path:
    repo_root = get_backend_root().parent
    schema_dir = repo_root / "schemas"
    schema_dir.mkdir(parents=True, exist_ok=True)
    return schema_dir


def export_structured_schemas() -> dict[str, Path]:
    schema_dir = get_schema_dir()

    schemas = {
        "jd.schema.json": JDExtraction.model_json_schema(),
        "profile.schema.json": ProfileExtraction.model_json_schema(),
        "project.schema.json": ProjectExtraction.model_json_schema(),
        "experience.schema.json": ExperienceRoleExtraction.model_json_schema(),
        "structured_extraction.schema.json": CombinedExtractionPayload.model_json_schema(),
    }

    exported: dict[str, Path] = {}
    for filename, schema in schemas.items():
        destination = schema_dir / filename
        destination.write_text(json.dumps(schema, indent=2), encoding="utf-8")
        exported[filename] = destination

    return exported
