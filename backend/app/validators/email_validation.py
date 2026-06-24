import json
from pathlib import Path

from app.core.paths import get_backend_root
from app.models.email import EmailContent


def validate_email_content(email: EmailContent) -> EmailContent:
    return EmailContent.model_validate(email.model_dump())


def get_email_schema_dir() -> Path:
    repo_root = get_backend_root().parent
    schema_dir = repo_root / "schemas"
    schema_dir.mkdir(parents=True, exist_ok=True)
    return schema_dir


def export_email_schema() -> dict[str, Path]:
    schema_dir = get_email_schema_dir()
    destination = schema_dir / "email_output.schema.json"
    destination.write_text(
        json.dumps(EmailContent.model_json_schema(), indent=2),
        encoding="utf-8",
    )
    return {"email_output.schema.json": destination}
