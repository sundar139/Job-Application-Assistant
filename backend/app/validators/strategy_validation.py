import json
from pathlib import Path

from app.core.paths import get_backend_root
from app.models.email import EmailContent
from app.models.networking import Contact, NetworkingStrategy
from app.models.strategy import ApplicationStrategy, InterviewPrep, StrategyPackage


def get_strategy_schema_dir() -> Path:
    repo_root = get_backend_root().parent
    schema_dir = repo_root / "schemas"
    schema_dir.mkdir(parents=True, exist_ok=True)
    return schema_dir


def export_strategy_schemas() -> dict[str, Path]:
    schema_dir = get_strategy_schema_dir()
    schema_map = {
        "email_output.schema.json": EmailContent.model_json_schema(),
        "application_strategy.schema.json": ApplicationStrategy.model_json_schema(),
        "interview_prep.schema.json": InterviewPrep.model_json_schema(),
        "networking_strategy.schema.json": NetworkingStrategy.model_json_schema(),
        "contact_tracker.schema.json": Contact.model_json_schema(),
        "strategy_package.schema.json": StrategyPackage.model_json_schema(),
    }

    destinations: dict[str, Path] = {}
    for filename, schema in schema_map.items():
        destination = schema_dir / filename
        destination.write_text(json.dumps(schema, indent=2), encoding="utf-8")
        destinations[filename] = destination

    return destinations
