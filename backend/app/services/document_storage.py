import uuid
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from app.core.paths import resolve_storage_dir


@dataclass
class StoredFile:
    original_filename: str
    stored_filename: str
    storage_path: str
    content_type: str | None
    size_bytes: int
    sha256_hex: str


class StorageError(Exception):
    pass


def _safe_extension(filename: str) -> str:
    suffix = Path(filename).suffix
    if suffix and len(suffix) <= 10:
        return suffix
    return ""


def store_upload(*, filename: str, content: bytes, content_type: str | None = None) -> StoredFile:
    storage_dir = resolve_storage_dir()
    storage_dir.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid.uuid4().hex}{_safe_extension(filename)}"
    file_path = storage_dir / stored_filename

    if file_path.exists():
        raise StorageError("Generated storage filename collision")

    digest = sha256(content).hexdigest()
    file_path.write_bytes(content)

    return StoredFile(
        original_filename=filename,
        stored_filename=stored_filename,
        storage_path=str(file_path.resolve()),
        content_type=content_type,
        size_bytes=len(content),
        sha256_hex=digest,
    )
