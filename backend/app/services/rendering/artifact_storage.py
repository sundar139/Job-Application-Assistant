import uuid
from pathlib import Path

from app.core.paths import get_backend_root


def build_artifact_directory(chat_id: str, artifact_id: str) -> Path:
    repo_root = get_backend_root().parent
    path = repo_root / "data" / "generated" / "applications" / chat_id / artifact_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def new_artifact_id() -> str:
    return str(uuid.uuid4())
