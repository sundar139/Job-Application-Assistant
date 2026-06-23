from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.db import models
from app.db.session import get_db
from app.models.document import DocumentRead
from app.services.chat_service import get_chat
from app.services.document_storage import StorageError, store_upload
from app.services.text_extraction import TextExtractionError, extract_text

router = APIRouter(prefix="/api", tags=["documents"])


@router.post(
    "/chats/{chat_id}/documents",
    response_model=DocumentRead,
    status_code=status.HTTP_201_CREATED,
)
async def upload_chat_document(
    chat_id: str,
    file: UploadFile = File(...),
    document_kind: str | None = Form(default=None),
    db: Session = Depends(get_db),
) -> DocumentRead:
    chat = get_chat(db, chat_id)
    if chat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")

    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty",
        )

    try:
        stored = store_upload(
            filename=file.filename or "upload.bin",
            content=content,
            content_type=file.content_type,
        )
        extracted_text = extract_text(stored.storage_path)
    except (StorageError, TextExtractionError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    document = models.Document(
        chat_id=chat_id,
        original_filename=stored.original_filename,
        stored_filename=stored.stored_filename,
        storage_path=stored.storage_path,
        content_type=stored.content_type,
        size_bytes=stored.size_bytes,
        sha256=stored.sha256_hex,
        document_kind=document_kind,
        extracted_text=extracted_text,
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    text_preview = (extracted_text or "")[:400]
    return DocumentRead(
        id=document.id,
        chat_id=document.chat_id,
        original_filename=document.original_filename,
        stored_filename=document.stored_filename,
        storage_path=document.storage_path,
        content_type=document.content_type,
        size_bytes=document.size_bytes,
        sha256=document.sha256,
        document_kind=document.document_kind,
        created_at=document.created_at,
        text_preview=text_preview,
    )
