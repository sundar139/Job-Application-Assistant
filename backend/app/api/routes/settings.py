from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.settings import (
    AppSettings,
    MemoryCreate,
    MemoryRead,
    NoteCreate,
    NoteRead,
    ReferenceCreate,
    ReferenceRead,
)
from app.services.settings_service import (
    create_memory,
    create_note,
    create_reference,
    delete_memory,
    delete_note,
    delete_reference,
    get_app_settings,
    list_memories,
    list_notes,
    list_references,
    save_app_settings,
)

router = APIRouter(prefix="/api", tags=["settings"])


@router.get("/settings", response_model=AppSettings)
def get_settings_route(db: Session = Depends(get_db)) -> AppSettings:
    return get_app_settings(db)


@router.put("/settings", response_model=AppSettings)
def put_settings_route(payload: AppSettings, db: Session = Depends(get_db)) -> AppSettings:
    return save_app_settings(db, payload)


@router.get("/memories", response_model=list[MemoryRead])
def list_memories_route(db: Session = Depends(get_db)) -> list[MemoryRead]:
    return [MemoryRead.model_validate(item) for item in list_memories(db)]


@router.post("/memories", response_model=MemoryRead, status_code=status.HTTP_201_CREATED)
def create_memory_route(payload: MemoryCreate, db: Session = Depends(get_db)) -> MemoryRead:
    return MemoryRead.model_validate(create_memory(db, payload))


@router.delete("/memories/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_memory_route(memory_id: str, db: Session = Depends(get_db)) -> None:
    if not delete_memory(db, memory_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Memory not found")


@router.get("/notes", response_model=list[NoteRead])
def list_notes_route(db: Session = Depends(get_db)) -> list[NoteRead]:
    return [NoteRead.model_validate(item) for item in list_notes(db)]


@router.post("/notes", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
def create_note_route(payload: NoteCreate, db: Session = Depends(get_db)) -> NoteRead:
    return NoteRead.model_validate(create_note(db, payload))


@router.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note_route(note_id: str, db: Session = Depends(get_db)) -> None:
    if not delete_note(db, note_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")


@router.get("/references", response_model=list[ReferenceRead])
def list_references_route(db: Session = Depends(get_db)) -> list[ReferenceRead]:
    return [ReferenceRead.model_validate(item) for item in list_references(db)]


@router.post("/references", response_model=ReferenceRead, status_code=status.HTTP_201_CREATED)
def create_reference_route(
    payload: ReferenceCreate,
    db: Session = Depends(get_db),
) -> ReferenceRead:
    return ReferenceRead.model_validate(create_reference(db, payload))


@router.delete("/references/{reference_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reference_route(reference_id: str, db: Session = Depends(get_db)) -> None:
    if not delete_reference(db, reference_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reference not found")
