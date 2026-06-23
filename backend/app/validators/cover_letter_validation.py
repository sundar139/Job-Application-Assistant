import json
from pathlib import Path

from app.core.paths import get_backend_root
from app.models.cover_letter import CoverLetterContent, CoverLetterValidationResult


def validate_cover_letter_content(content: CoverLetterContent) -> CoverLetterContent:
    return CoverLetterContent.model_validate(content.model_dump())


def get_cover_letter_schema_dir() -> Path:
    repo_root = get_backend_root().parent
    schema_dir = repo_root / "schemas"
    schema_dir.mkdir(parents=True, exist_ok=True)
    return schema_dir


def export_cover_letter_schemas() -> dict[str, Path]:
    schema_dir = get_cover_letter_schema_dir()
    schema_map = {
        "cover_letter_content.schema.json": CoverLetterContent.model_json_schema(),
        "cover_letter_validation.schema.json": CoverLetterValidationResult.model_json_schema(),
    }

    destinations: dict[str, Path] = {}
    for filename, schema in schema_map.items():
        destination = schema_dir / filename
        destination.write_text(json.dumps(schema, indent=2), encoding="utf-8")
        destinations[filename] = destination

    return destinations
