from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.cover_letter import (
    CoverLetterContent,
    CoverLetterGenerationRequest,
    CoverLetterGenerationResponse,
)
from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent
from app.services.cover_letter.cover_letter_generator import generate_cover_letter_content
from app.services.cover_letter_generation_service import (
    generate_and_persist_cover_letter_content,
    get_latest_cover_letter_content,
)
from app.services.resume_generation_service import (
    get_latest_fit_report_for_chat,
    get_latest_resume_content,
    get_latest_structured_sources_for_chat,
)

router = APIRouter(prefix="/api", tags=["cover-letter"])


class CoverLetterGenerateInput(BaseModel):
    fit_report: FitReport
    job_description: JDExtraction
    resume_content: ResumeContent
    profile: ProfileExtraction
    projects: list[ProjectExtraction] = Field(default_factory=list)
    experience: list[ExperienceRoleExtraction] = Field(default_factory=list)
    chat_id: str | None = None

    model_config = ConfigDict(extra="forbid")


@router.post("/cover-letter/generate", response_model=CoverLetterGenerationResponse)
def generate_cover_letter_direct(
    payload: CoverLetterGenerateInput,
    _: Session = Depends(get_db),
) -> CoverLetterGenerationResponse:
    return generate_cover_letter_content(
        CoverLetterGenerationRequest(
            chat_id=payload.chat_id,
            fit_report=payload.fit_report,
            job_description=payload.job_description,
            resume_content=payload.resume_content,
            profile=payload.profile,
            projects=payload.projects,
            experience=payload.experience,
        )
    )


@router.post(
    "/chats/{chat_id}/cover-letter/generate",
    response_model=CoverLetterGenerationResponse,
)
def generate_cover_letter_for_chat(
    chat_id: str,
    db: Session = Depends(get_db),
) -> CoverLetterGenerationResponse:
    fit_report = get_latest_fit_report_for_chat(db, chat_id)
    if fit_report is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing fit report for chat",
        )

    resume_content = get_latest_resume_content(db, chat_id)
    if resume_content is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume content not found",
        )

    jd, profile, projects, experience = get_latest_structured_sources_for_chat(db, chat_id)
    return generate_and_persist_cover_letter_content(
        db,
        CoverLetterGenerationRequest(
            chat_id=chat_id,
            fit_report=fit_report,
            job_description=jd,
            resume_content=resume_content,
            profile=profile,
            projects=projects,
            experience=experience,
        ),
    )


@router.get("/chats/{chat_id}/cover-letter/latest", response_model=CoverLetterContent)
def get_latest_cover_letter_for_chat(
    chat_id: str,
    db: Session = Depends(get_db),
) -> CoverLetterContent:
    content = get_latest_cover_letter_content(db, chat_id)
    if content is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cover letter content not found",
        )
    return content
