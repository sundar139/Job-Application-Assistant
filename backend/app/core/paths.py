from pathlib import Path

from app.core.config import get_settings


def get_backend_root() -> Path:
    return Path(__file__).resolve().parents[2]


def resolve_storage_dir() -> Path:
    settings = get_settings()
    storage_dir = Path(settings.storage_dir)
    if not storage_dir.is_absolute():
        storage_dir = get_backend_root() / storage_dir
    storage_dir.mkdir(parents=True, exist_ok=True)
    return storage_dir


def resolve_data_dir() -> Path:
    data_dir = get_backend_root() / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir
