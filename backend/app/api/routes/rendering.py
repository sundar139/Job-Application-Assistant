from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.cover_letter import CoverLetterContent
from app.models.rendering import ApplicationRenderResult, RenderResult
from app.models.resume import ResumeContent
from app.services.rendering_service import (
    get_artifact,
    list_artifacts_for_chat,
    render_cover_letter,
    render_latest_application_for_chat,
    render_resume,
)

router = APIRouter(prefix="/api", tags=["rendering"])


class ResumeRenderInput(BaseModel):
    chat_id: str
    resume_content: ResumeContent

    model_config = ConfigDict(extra="forbid")


class CoverLetterRenderInput(BaseModel):
    chat_id: str
    cover_letter_content: CoverLetterContent

    model_config = ConfigDict(extra="forbid")


@router.post("/render/resume", response_model=RenderResult)
def render_resume_direct(payload: ResumeRenderInput, db: Session = Depends(get_db)) -> RenderResult:
    return render_resume(db, chat_id=payload.chat_id, content=payload.resume_content)


@router.post("/render/cover-letter", response_model=RenderResult)
def render_cover_letter_direct(
    payload: CoverLetterRenderInput,
    db: Session = Depends(get_db),
) -> RenderResult:
    return render_cover_letter(db, chat_id=payload.chat_id, content=payload.cover_letter_content)


@router.post("/chats/{chat_id}/render/application", response_model=ApplicationRenderResult)
def render_application(chat_id: str, db: Session = Depends(get_db)) -> ApplicationRenderResult:
    resume_result, cover_letter_result = render_latest_application_for_chat(db, chat_id=chat_id)
    return ApplicationRenderResult(resume=resume_result, cover_letter=cover_letter_result)


@router.get("/chats/{chat_id}/artifacts", response_model=list[RenderResult])
def list_artifacts(chat_id: str, db: Session = Depends(get_db)) -> list[RenderResult]:
    return list_artifacts_for_chat(db, chat_id)


@router.get("/artifacts/{artifact_id}", response_model=RenderResult)
def get_artifact_detail(artifact_id: str, db: Session = Depends(get_db)) -> RenderResult:
    artifact = get_artifact(db, artifact_id)
    if artifact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artifact not found")
    return artifact
