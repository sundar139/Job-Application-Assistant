from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.db import models
from app.db.session import get_db
from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitAnalysisRequest, FitAnalysisResponse, FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.services.fit_analysis_service import (
    get_persisted_fit_report,
    list_persisted_fit_reports,
    run_fit_analysis,
)

router = APIRouter(prefix="/api", tags=["fit"])


class FitAnalysisInput(BaseModel):
    job_description: JDExtraction
    profile: ProfileExtraction
    projects: list[ProjectExtraction] = Field(default_factory=list)
    experience: list[ExperienceRoleExtraction] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


@router.post("/chats/{chat_id}/fit-analysis", response_model=FitAnalysisResponse)
def run_fit_analysis_route(
    chat_id: str,
    payload: FitAnalysisInput,
    db: Session = Depends(get_db),
) -> FitAnalysisResponse:
    request = FitAnalysisRequest(
        chat_id=chat_id,
        job_description=payload.job_description,
        profile=payload.profile,
        projects=payload.projects,
        experience=payload.experience,
    )
    return run_fit_analysis(db, request)


@router.get("/chats/{chat_id}/fit-analysis", response_model=list[FitReport])
def list_fit_analysis_route(chat_id: str, db: Session = Depends(get_db)) -> list[FitReport]:
    return list_persisted_fit_reports(db, chat_id)


@router.get("/chats/{chat_id}/fit-analysis/{fit_report_id}", response_model=FitAnalysisResponse)
def get_fit_analysis_route(
    chat_id: str,
    fit_report_id: str,
    db: Session = Depends(get_db),
) -> FitAnalysisResponse:
    row = db.get(models.FitReport, fit_report_id)
    if row is None or row.chat_id != chat_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Fit report not found")

    report = get_persisted_fit_report(db, fit_report_id)
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Fit report not found")
    return FitAnalysisResponse(report=report)