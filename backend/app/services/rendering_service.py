import json

from fastapi import HTTPException, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db import models
from app.models.cover_letter import CoverLetterContent
from app.models.rendering import RenderResult
from app.models.resume import ResumeContent
from app.services.chat_service import get_chat
from app.services.cover_letter_generation_service import get_latest_cover_letter_content
from app.services.metrics import pipeline_metrics
from app.services.rendering.document_renderer import (
    render_cover_letter_document,
    render_resume_document,
)
from app.services.resume_generation_service import get_latest_resume_content


def _persist_render_artifact(db: Session, result: RenderResult) -> None:
    artifact = result.artifact
    payload = json.dumps(result.model_dump(mode="json"), ensure_ascii=False)
    db.add(
        models.GeneratedArtifact(
            id=artifact.artifact_id,
            chat_id=artifact.chat_id,
            artifact_type=artifact.artifact_type,
            content=payload,
        )
    )
    db.commit()
    pipeline_metrics.record_rendering(
        db,
        chat_id=artifact.chat_id,
        artifact_type=artifact.artifact_type,
        success=bool(artifact.compile_success),
        page_count=artifact.page_count,
        error_count=len(artifact.errors or []),
    )


def render_resume(db: Session, *, chat_id: str, content: ResumeContent) -> RenderResult:
    if get_chat(db, chat_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    result = render_resume_document(content, chat_id=chat_id)
    _persist_render_artifact(db, result)
    return result


def render_cover_letter(
    db: Session,
    *,
    chat_id: str,
    content: CoverLetterContent,
) -> RenderResult:
    if get_chat(db, chat_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    result = render_cover_letter_document(content, chat_id=chat_id)
    _persist_render_artifact(db, result)
    return result


def render_latest_application_for_chat(
    db: Session,
    *,
    chat_id: str,
) -> tuple[RenderResult, RenderResult]:
    resume = get_latest_resume_content(db, chat_id)
    if resume is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume content not found",
        )

    cover_letter = get_latest_cover_letter_content(db, chat_id)
    if cover_letter is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cover letter content not found",
        )

    resume_result = render_resume(db, chat_id=chat_id, content=resume)
    cover_letter_result = render_cover_letter(db, chat_id=chat_id, content=cover_letter)
    return resume_result, cover_letter_result


def list_artifacts_for_chat(db: Session, chat_id: str) -> list[RenderResult]:
    stmt = (
        select(models.GeneratedArtifact)
        .where(models.GeneratedArtifact.chat_id == chat_id)
        .order_by(desc(models.GeneratedArtifact.created_at))
    )
    rows = db.scalars(stmt).all()
    return [RenderResult.model_validate(json.loads(row.content)) for row in rows if row.content]


def get_artifact(db: Session, artifact_id: str) -> RenderResult | None:
    row = db.get(models.GeneratedArtifact, artifact_id)
    if row is None or not row.content:
        return None
    return RenderResult.model_validate(json.loads(row.content))
