from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.extraction import CombinedExtractionPayload, ExtractionInput
from app.services.structured_extraction_service import (
    ExtractionRunRequest,
    extract_experience,
    extract_jd,
    extract_profile,
    extract_projects,
    run_chat_structured_extraction,
)

router = APIRouter(prefix="/api", tags=["extraction"])


class ExtractionRunInput(BaseModel):
    job_description_document_id: str | None = None
    resume_document_id: str | None = None
    projects_document_id: str | None = None
    experience_document_id: str | None = None

    model_config = ConfigDict(extra="forbid")


@router.post("/extraction/jd")
def extract_jd_route(payload: ExtractionInput, db: Session = Depends(get_db)) -> dict:
    result = extract_jd(db, payload)
    return result.model_dump()


@router.post("/extraction/profile")
def extract_profile_route(payload: ExtractionInput, db: Session = Depends(get_db)) -> dict:
    result = extract_profile(db, payload)
    return result.model_dump()


@router.post("/extraction/projects")
def extract_projects_route(payload: ExtractionInput, db: Session = Depends(get_db)) -> list[dict]:
    result = extract_projects(db, payload)
    return [item.model_dump() for item in result]


@router.post("/extraction/experience")
def extract_experience_route(payload: ExtractionInput, db: Session = Depends(get_db)) -> list[dict]:
    result = extract_experience(db, payload)
    return [item.model_dump() for item in result]


@router.post("/chats/{chat_id}/extraction/run")
def run_extraction_route(
    chat_id: str,
    payload: ExtractionRunInput,
    db: Session = Depends(get_db),
) -> dict:
    request = ExtractionRunRequest(
        job_description_document_id=payload.job_description_document_id,
        resume_document_id=payload.resume_document_id,
        projects_document_id=payload.projects_document_id,
        experience_document_id=payload.experience_document_id,
    )
    combined: CombinedExtractionPayload = run_chat_structured_extraction(
        db, chat_id=chat_id, request=request
    )
    return combined.model_dump()
