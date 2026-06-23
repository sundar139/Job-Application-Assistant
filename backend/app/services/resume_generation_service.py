import json

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db import models
from app.models.resume import ResumeContent, ResumeGenerationRequest, ResumeGenerationResponse
from app.services.chat_service import get_chat
from app.services.resume.resume_generator import generate_resume_content


def generate_and_persist_resume_content(
    db: Session,
    request: ResumeGenerationRequest,
) -> ResumeGenerationResponse:
    if request.chat_id and get_chat(db, request.chat_id) is None:
        raise ValueError("Chat not found")

    response = generate_resume_content(request)
    if response.blocked or response.resume_content is None:
        return response

    assert response.resume_content is not None
    validation_status = "invalid"
    if response.validation_result and response.validation_result.is_valid:
        validation_status = "valid"

    record = models.ResumeContentRecord(
        chat_id=request.chat_id or response.resume_content.chat_id,
        fit_report_id=response.resume_content.fit_report_id,
        payload_json=json.dumps(
            response.resume_content.model_dump(mode="json"),
            ensure_ascii=False,
        ),
        validation_status=validation_status,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    persisted = response.resume_content.model_copy(update={"chat_id": record.chat_id})
    return response.model_copy(update={"resume_content": persisted})


def get_latest_resume_content(db: Session, chat_id: str) -> ResumeContent | None:
    stmt = (
        select(models.ResumeContentRecord)
        .where(models.ResumeContentRecord.chat_id == chat_id)
        .order_by(desc(models.ResumeContentRecord.created_at))
    )
    row = db.scalars(stmt).first()
    if row is None:
        return None
    payload = json.loads(row.payload_json)
    return ResumeContent.model_validate(payload)
