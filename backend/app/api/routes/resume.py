from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent, ResumeGenerationRequest, ResumeGenerationResponse
from app.services.resume.resume_generator import generate_resume_content
from app.services.resume.resume_validator import validate_resume_content
from app.services.resume_generation_service import (
    generate_and_persist_resume_content,
    get_latest_fit_report_for_chat,
    get_latest_resume_content,
    get_latest_structured_sources_for_chat,
)

router = APIRouter(prefix="/api", tags=["resume"])


class DirectResumeGenerateInput(BaseModel):
    fit_report: FitReport
    job_description: JDExtraction
    profile: ProfileExtraction
    projects: list[ProjectExtraction] = Field(default_factory=list)
    experience: list[ExperienceRoleExtraction] = Field(default_factory=list)
    chat_id: str | None = None

    model_config = ConfigDict(extra="forbid")


class ResumeValidateInput(BaseModel):
    resume_content: ResumeContent
    profile: ProfileExtraction
    projects: list[ProjectExtraction] = Field(default_factory=list)
    experience: list[ExperienceRoleExtraction] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


@router.post("/resume/generate", response_model=ResumeGenerationResponse)
def generate_resume_direct(
    payload: DirectResumeGenerateInput,
    _: Session = Depends(get_db),
) -> ResumeGenerationResponse:
    return generate_resume_content(
        ResumeGenerationRequest(
            chat_id=payload.chat_id,
            fit_report=payload.fit_report,
            job_description=payload.job_description,
            profile=payload.profile,
            projects=payload.projects,
            experience=payload.experience,
        ),
    )


@router.post("/chats/{chat_id}/resume/generate", response_model=ResumeGenerationResponse)
def generate_resume_for_chat(
    chat_id: str,
    db: Session = Depends(get_db),
) -> ResumeGenerationResponse:
    fit_report = get_latest_fit_report_for_chat(db, chat_id)
    if fit_report is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing fit report for chat",
        )

    jd, profile, projects, experience = get_latest_structured_sources_for_chat(db, chat_id)
    return generate_and_persist_resume_content(
        db,
        ResumeGenerationRequest(
            chat_id=chat_id,
            fit_report=fit_report,
            job_description=jd,
            profile=profile,
            projects=projects,
            experience=experience,
        ),
    )


@router.get("/chats/{chat_id}/resume/latest", response_model=ResumeContent)
def get_latest_resume_for_chat(chat_id: str, db: Session = Depends(get_db)) -> ResumeContent:
    content = get_latest_resume_content(db, chat_id)
    if content is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume content not found",
        )
    return content


@router.post("/resume/validate")
def validate_resume(payload: ResumeValidateInput) -> dict:
    result = validate_resume_content(
        payload.resume_content,
        profile=payload.profile,
        projects=payload.projects,
        experience=payload.experience,
    )
    return result.model_dump()


@router.get("/chats/{chat_id}/resume/ats")
def get_latest_ats_for_chat(chat_id: str, db: Session = Depends(get_db)) -> dict:
    content = get_latest_resume_content(db, chat_id)
    if content is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume content not found",
        )
    return content.ats_report.model_dump()
