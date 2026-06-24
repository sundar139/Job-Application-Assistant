from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.paths import resolve_data_dir
from app.db.session import get_db
from app.services.rendering_service import get_artifact

router = APIRouter(prefix="/api", tags=["desktop"])


def _safe_pdf_path(pdf_path: str | None) -> Path:
    """Resolve a stored PDF path, rejecting anything outside the data directory."""
    if not pdf_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No rendered PDF is available for this artifact.",
        )

    data_dir = resolve_data_dir().resolve()
    candidate = Path(pdf_path)
    if not candidate.is_absolute():
        candidate = data_dir / candidate
    resolved = candidate.resolve()

    if not resolved.is_relative_to(data_dir):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Artifact path is outside the permitted directory.",
        )
    if not resolved.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rendered PDF file is missing.",
        )
    return resolved


@router.get("/artifacts/{artifact_id}/download")
def download_artifact(artifact_id: str, db: Session = Depends(get_db)) -> FileResponse:
    result = get_artifact(db, artifact_id)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artifact not found")

    pdf_path = _safe_pdf_path(result.artifact.pdf_path)
    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=f"{result.artifact.artifact_type}-{artifact_id}.pdf",
    )
