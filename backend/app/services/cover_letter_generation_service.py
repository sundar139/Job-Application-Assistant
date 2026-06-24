import json

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db import models
from app.models.cover_letter import (
    CoverLetterContent,
    CoverLetterGenerationRequest,
    CoverLetterGenerationResponse,
)
from app.services.chat_service import get_chat
from app.services.cover_letter.cover_letter_generator import generate_cover_letter_content
from app.services.metrics import pipeline_metrics


def generate_and_persist_cover_letter_content(
    db: Session,
    request: CoverLetterGenerationRequest,
) -> CoverLetterGenerationResponse:
    if request.chat_id and get_chat(db, request.chat_id) is None:
        raise ValueError("Chat not found")

    response = generate_cover_letter_content(request)
    if response.blocked or response.cover_letter_content is None:
        pipeline_metrics.record_cover_letter_generation(
            db, chat_id=request.chat_id, cover_letter_content=None, blocked=True
        )
        return response

    validation_status = "invalid"
    if response.validation_result and response.validation_result.is_valid:
        validation_status = "valid"

    resume_content_row = None
    if request.chat_id:
        resume_stmt = (
            select(models.ResumeContentRecord)
            .where(models.ResumeContentRecord.chat_id == request.chat_id)
            .order_by(desc(models.ResumeContentRecord.created_at))
        )
        resume_content_row = db.scalars(resume_stmt).first()

    record = models.CoverLetterContentRecord(
        chat_id=request.chat_id or response.cover_letter_content.chat_id,
        fit_report_id=response.cover_letter_content.fit_report_id,
        resume_content_id=resume_content_row.id if resume_content_row else None,
        payload_json=json.dumps(
            response.cover_letter_content.model_dump(mode="json"),
            ensure_ascii=False,
        ),
        validation_status=validation_status,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    persisted = response.cover_letter_content.model_copy(update={"chat_id": record.chat_id})
    pipeline_metrics.record_cover_letter_generation(
        db, chat_id=record.chat_id, cover_letter_content=persisted
    )
    return response.model_copy(update={"cover_letter_content": persisted})


def get_latest_cover_letter_content(db: Session, chat_id: str) -> CoverLetterContent | None:
    stmt = (
        select(models.CoverLetterContentRecord)
        .where(models.CoverLetterContentRecord.chat_id == chat_id)
        .order_by(desc(models.CoverLetterContentRecord.created_at))
    )
    row = db.scalars(stmt).first()
    if row is None:
        return None
    return CoverLetterContent.model_validate(json.loads(row.payload_json))
