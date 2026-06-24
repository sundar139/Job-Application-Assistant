from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db import models
from app.db.session import get_db
from app.models.email import EmailContent, EmailGenerationResponse
from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent
from app.models.strategy import (
    StrategyGenerationRequest,
    StrategyGenerationResponse,
    StrategyPackage,
)
from app.services.resume_generation_service import (
    get_latest_fit_report_for_chat,
    get_latest_resume_content,
    get_latest_structured_sources_for_chat,
)
from app.services.strategy.email_generator import generate_emails
from app.services.strategy.strategy_package_service import (
    build_strategy_package,
    generate_and_persist_strategy_package,
    get_latest_strategy_package,
    list_generated_emails,
    persist_generated_emails,
)

router = APIRouter(prefix="/api", tags=["strategy"])


class EmailGenerateInput(BaseModel):
    fit_report: FitReport
    job_description: JDExtraction
    resume_content: ResumeContent | None = None
    profile: ProfileExtraction
    projects: list[ProjectExtraction] = Field(default_factory=list)
    experience: list[ExperienceRoleExtraction] = Field(default_factory=list)
    chat_id: str | None = None
    cover_letter_content_id: str | None = None
    email_types: list[str] | None = None

    model_config = ConfigDict(extra="forbid")

    def to_request(self) -> StrategyGenerationRequest:
        return StrategyGenerationRequest(
            chat_id=self.chat_id,
            fit_report=self.fit_report,
            job_description=self.job_description,
            resume_content=self.resume_content,
            cover_letter_content_id=self.cover_letter_content_id,
            profile=self.profile,
            projects=self.projects,
            experience=self.experience,
        )


def _latest_cover_letter_id(db: Session, chat_id: str) -> str | None:
    stmt = (
        select(models.CoverLetterContentRecord)
        .where(models.CoverLetterContentRecord.chat_id == chat_id)
        .order_by(desc(models.CoverLetterContentRecord.created_at))
    )
    row = db.scalars(stmt).first()
    return row.id if row else None


def _load_chat_request(db: Session, chat_id: str) -> StrategyGenerationRequest:
    fit_report = get_latest_fit_report_for_chat(db, chat_id)
    if fit_report is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing fit report for chat",
        )

    resume_content = get_latest_resume_content(db, chat_id)
    if resume_content is None and fit_report.overall_score >= 60.0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing resume content for an apply-ready strategy package",
        )

    jd, profile, projects, experience = get_latest_structured_sources_for_chat(db, chat_id)
    return StrategyGenerationRequest(
        chat_id=chat_id,
        fit_report=fit_report,
        job_description=jd,
        resume_content=resume_content,
        cover_letter_content_id=_latest_cover_letter_id(db, chat_id),
        profile=profile,
        projects=projects,
        experience=experience,
    )


@router.post("/strategy/generate", response_model=StrategyGenerationResponse)
def generate_strategy_direct(
    payload: StrategyGenerationRequest,
    _: Session = Depends(get_db),
) -> StrategyGenerationResponse:
    return build_strategy_package(payload)


@router.post(
    "/chats/{chat_id}/strategy/generate",
    response_model=StrategyGenerationResponse,
)
def generate_strategy_for_chat(
    chat_id: str,
    db: Session = Depends(get_db),
) -> StrategyGenerationResponse:
    request = _load_chat_request(db, chat_id)
    return generate_and_persist_strategy_package(db, request)


@router.get("/chats/{chat_id}/strategy/latest", response_model=StrategyPackage)
def latest_strategy_for_chat(
    chat_id: str,
    db: Session = Depends(get_db),
) -> StrategyPackage:
    package = get_latest_strategy_package(db, chat_id)
    if package is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Strategy package not found",
        )
    return package


@router.post("/emails/generate", response_model=EmailGenerationResponse)
def generate_emails_direct(
    payload: EmailGenerateInput,
    _: Session = Depends(get_db),
) -> EmailGenerationResponse:
    return generate_emails(payload.to_request(), email_types=payload.email_types)


@router.post("/chats/{chat_id}/emails/generate", response_model=EmailGenerationResponse)
def generate_emails_for_chat(
    chat_id: str,
    db: Session = Depends(get_db),
) -> EmailGenerationResponse:
    request = _load_chat_request(db, chat_id)
    response = generate_emails(request)
    if not response.blocked and response.emails:
        persist_generated_emails(db, chat_id, response.emails)
    return response


@router.get("/chats/{chat_id}/emails", response_model=list[EmailContent])
def list_emails_for_chat(
    chat_id: str,
    db: Session = Depends(get_db),
) -> list[EmailContent]:
    return list_generated_emails(db, chat_id)
