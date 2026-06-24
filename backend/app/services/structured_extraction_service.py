import json

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.db import models
from app.models.experience import ExperienceRoleExtraction
from app.models.extraction import CombinedExtractionPayload, ExtractionInput
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.services.chat_service import get_chat
from app.services.extraction.experience_parser import parse_experience_text
from app.services.extraction.jd_parser import parse_jd_text
from app.services.extraction.profile_parser import parse_profile_text
from app.services.extraction.projects_parser import parse_projects_text
from app.services.metrics import pipeline_metrics
from app.validators.structured_output import (
    StructuredValidationError,
    validate_extraction_input,
)


class ExtractionRunRequest:
    def __init__(
        self,
        job_description_document_id: str | None = None,
        resume_document_id: str | None = None,
        projects_document_id: str | None = None,
        experience_document_id: str | None = None,
    ) -> None:
        self.job_description_document_id = job_description_document_id
        self.resume_document_id = resume_document_id
        self.projects_document_id = projects_document_id
        self.experience_document_id = experience_document_id


def _fetch_document_text(db: Session, document_id: str) -> tuple[models.Document, str]:
    document = db.get(models.Document, document_id)
    if document is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    text = (document.extracted_text or "").strip()
    if not text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document has no extracted text",
        )
    return document, text


def _resolve_input_text(
    db: Session, payload: ExtractionInput
) -> tuple[str, models.Document | None]:
    try:
        validate_extraction_input(payload)
    except StructuredValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    if payload.text and payload.text.strip():
        return payload.text.strip(), None

    assert payload.document_id is not None
    document, text = _fetch_document_text(db, payload.document_id)
    return text, document


def _persist_structured_output(
    db: Session,
    *,
    chat_id: str | None,
    document_id: str | None,
    extraction_kind: str,
    payload_json: str,
    validation_status: str = "valid",
) -> models.StructuredExtraction:
    row = models.StructuredExtraction(
        chat_id=chat_id,
        document_id=document_id,
        extraction_kind=extraction_kind,
        payload_json=payload_json,
        validation_status=validation_status,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    pipeline_metrics.record_extraction(
        db,
        chat_id=chat_id,
        extraction_kind=extraction_kind,
        status="success" if validation_status == "valid" else "warning",
    )
    return row


def extract_jd(db: Session, payload: ExtractionInput) -> JDExtraction:
    text, _ = _resolve_input_text(db, payload)
    return parse_jd_text(text)


def extract_profile(db: Session, payload: ExtractionInput) -> ProfileExtraction:
    text, _ = _resolve_input_text(db, payload)
    return parse_profile_text(text)


def extract_projects(db: Session, payload: ExtractionInput) -> list[ProjectExtraction]:
    text, _ = _resolve_input_text(db, payload)
    return parse_projects_text(text)


def extract_experience(db: Session, payload: ExtractionInput) -> list[ExperienceRoleExtraction]:
    text, _ = _resolve_input_text(db, payload)
    return parse_experience_text(text)


def run_chat_structured_extraction(
    db: Session,
    *,
    chat_id: str,
    request: ExtractionRunRequest,
) -> CombinedExtractionPayload:
    chat = get_chat(db, chat_id)
    if chat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")

    combined = CombinedExtractionPayload()

    if request.job_description_document_id:
        jd_doc, jd_text = _fetch_document_text(db, request.job_description_document_id)
        jd_payload = parse_jd_text(jd_text)
        combined.job_description = jd_payload
        _persist_structured_output(
            db,
            chat_id=chat_id,
            document_id=jd_doc.id,
            extraction_kind="job_description",
            payload_json=json.dumps(jd_payload.model_dump(), ensure_ascii=False),
        )

    if request.resume_document_id:
        resume_doc, resume_text = _fetch_document_text(db, request.resume_document_id)
        profile_payload = parse_profile_text(resume_text)
        combined.profile = profile_payload
        _persist_structured_output(
            db,
            chat_id=chat_id,
            document_id=resume_doc.id,
            extraction_kind="resume",
            payload_json=json.dumps(profile_payload.model_dump(), ensure_ascii=False),
        )

    if request.projects_document_id:
        projects_doc, projects_text = _fetch_document_text(db, request.projects_document_id)
        project_payload = parse_projects_text(projects_text)
        combined.projects = project_payload
        _persist_structured_output(
            db,
            chat_id=chat_id,
            document_id=projects_doc.id,
            extraction_kind="projects",
            payload_json=json.dumps(
                [item.model_dump() for item in project_payload],
                ensure_ascii=False,
            ),
        )

    if request.experience_document_id:
        experience_doc, experience_text = _fetch_document_text(db, request.experience_document_id)
        experience_payload = parse_experience_text(experience_text)
        combined.experience = experience_payload
        _persist_structured_output(
            db,
            chat_id=chat_id,
            document_id=experience_doc.id,
            extraction_kind="experience",
            payload_json=json.dumps(
                [item.model_dump() for item in experience_payload],
                ensure_ascii=False,
            ),
        )

    return combined
