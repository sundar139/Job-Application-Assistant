from datetime import datetime

from pydantic import BaseModel


class DocumentRead(BaseModel):
    id: str
    chat_id: str | None
    original_filename: str
    stored_filename: str
    storage_path: str
    content_type: str | None
    size_bytes: int
    sha256: str
    document_kind: str | None
    created_at: datetime
    text_preview: str
