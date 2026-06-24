from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.models.settings import (
    AppSettings,
    MemoryCreate,
    NoteCreate,
    ReferenceCreate,
    default_app_settings,
)

_SETTINGS_KEY = "app_settings"


def get_app_settings(db: Session) -> AppSettings:
    row = db.get(models.AppSetting, _SETTINGS_KEY)
    if row is None:
        return default_app_settings()
    try:
        return AppSettings.model_validate_json(row.value)
    except ValueError:
        # Corrupt or outdated payload falls back to defaults rather than failing.
        return default_app_settings()


def save_app_settings(db: Session, settings: AppSettings) -> AppSettings:
    payload = settings.model_dump_json()
    row = db.get(models.AppSetting, _SETTINGS_KEY)
    if row is None:
        row = models.AppSetting(key=_SETTINGS_KEY, value=payload)
        db.add(row)
    else:
        row.value = payload
    db.commit()
    return settings


def list_memories(db: Session) -> list[models.Memory]:
    stmt = select(models.Memory).where(models.Memory.chat_id.is_(None)).order_by(models.Memory.key)
    return list(db.scalars(stmt).all())


def create_memory(db: Session, payload: MemoryCreate) -> models.Memory:
    memory = models.Memory(key=payload.key, value=payload.value)
    db.add(memory)
    db.commit()
    db.refresh(memory)
    return memory


def delete_memory(db: Session, memory_id: str) -> bool:
    memory = db.get(models.Memory, memory_id)
    if memory is None:
        return False
    db.delete(memory)
    db.commit()
    return True


def list_notes(db: Session) -> list[models.Note]:
    stmt = (
        select(models.Note)
        .where(models.Note.chat_id.is_(None))
        .order_by(models.Note.created_at.desc())
    )
    return list(db.scalars(stmt).all())


def create_note(db: Session, payload: NoteCreate) -> models.Note:
    note = models.Note(content=payload.content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def delete_note(db: Session, note_id: str) -> bool:
    note = db.get(models.Note, note_id)
    if note is None:
        return False
    db.delete(note)
    db.commit()
    return True


def list_references(db: Session) -> list[models.Reference]:
    stmt = (
        select(models.Reference)
        .where(models.Reference.chat_id.is_(None))
        .order_by(models.Reference.source_type)
    )
    return list(db.scalars(stmt).all())


def create_reference(db: Session, payload: ReferenceCreate) -> models.Reference:
    reference = models.Reference(
        source_type=payload.source_type,
        source_value=payload.source_value,
    )
    db.add(reference)
    db.commit()
    db.refresh(reference)
    return reference


def delete_reference(db: Session, reference_id: str) -> bool:
    reference = db.get(models.Reference, reference_id)
    if reference is None:
        return False
    db.delete(reference)
    db.commit()
    return True
