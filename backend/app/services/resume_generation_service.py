import json

from fastapi import HTTPException, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db import models
from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent, ResumeGenerationRequest, ResumeGenerationResponse
from app.services.chat_service import get_chat
from app.services.metrics import pipeline_metrics
from app.services.resume.resume_generator import generate_resume_content


def generate_and_persist_resume_content(
    db: Session,
    request: ResumeGenerationRequest,
) -> ResumeGenerationResponse:
    if request.chat_id and get_chat(db, request.chat_id) is None:
        raise ValueError("Chat not found")

    response = generate_resume_content(request)
    if response.blocked or response.resume_content is None:
        pipeline_metrics.record_resume_generation(
            db, chat_id=request.chat_id, resume_content=None, blocked=True
        )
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
    pipeline_metrics.record_resume_generation(
        db, chat_id=record.chat_id, resume_content=persisted
    )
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


def get_latest_fit_report_for_chat(db: Session, chat_id: str) -> FitReport | None:
    stmt = (
        select(models.FitReport)
        .where(models.FitReport.chat_id == chat_id)
        .order_by(desc(models.FitReport.created_at))
    )
    row = db.scalars(stmt).first()
    if row is None or not row.summary:
        return None
    return FitReport.model_validate(json.loads(row.summary))


def get_latest_structured_sources_for_chat(
    db: Session,
    chat_id: str,
) -> tuple[
    JDExtraction,
    ProfileExtraction,
    list[ProjectExtraction],
    list[ExperienceRoleExtraction],
]:
    def _fetch(kind: str) -> models.StructuredExtraction | None:
        stmt = (
            select(models.StructuredExtraction)
            .where(
                models.StructuredExtraction.chat_id == chat_id,
                models.StructuredExtraction.extraction_kind == kind,
            )
            .order_by(desc(models.StructuredExtraction.created_at))
        )
        return db.scalars(stmt).first()

    jd_row = _fetch("job_description")
    profile_row = _fetch("resume")
    projects_row = _fetch("projects")
    experience_row = _fetch("experience")

    if jd_row is None or profile_row is None or projects_row is None or experience_row is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing structured extraction payloads for chat",
        )

    jd = JDExtraction.model_validate(json.loads(jd_row.payload_json))
    profile = ProfileExtraction.model_validate(json.loads(profile_row.payload_json))
    projects = [
        ProjectExtraction.model_validate(item)
        for item in json.loads(projects_row.payload_json)
    ]
    experience = [
        ExperienceRoleExtraction.model_validate(item)
        for item in json.loads(experience_row.payload_json)
    ]
    return jd, profile, projects, experience
