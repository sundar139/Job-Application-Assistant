from datetime import UTC, datetime

from sqlalchemy import asc, select
from sqlalchemy.orm import Session

from app.db import models
from app.models.networking import Contact, ContactCreate, ContactUpdate
from app.services.chat_service import get_chat


def _to_model(row: models.Contact) -> Contact:
    return Contact(
        id=row.id,
        chat_id=row.chat_id,
        name=row.name,
        company=row.company,
        role_or_title=row.role_or_title,
        source=row.source,
        priority=row.priority,
        status=row.status,
        search_query_used=row.search_query_used,
        linkedin_url=row.linkedin_url,
        email=row.email,
        notes=row.notes,
        last_contacted_at=row.last_contacted_at,
        next_follow_up_at=row.next_follow_up_at,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _record_event(
    db: Session,
    *,
    contact_id: str,
    chat_id: str | None,
    event_type: str,
    detail: str | None = None,
) -> None:
    db.add(
        models.ContactEvent(
            contact_id=contact_id,
            chat_id=chat_id,
            event_type=event_type,
            detail=detail,
        )
    )


def create_contact(db: Session, chat_id: str, payload: ContactCreate) -> Contact:
    if get_chat(db, chat_id) is None:
        raise ValueError("Chat not found")

    row = models.Contact(
        chat_id=chat_id,
        name=payload.name,
        company=payload.company,
        role_or_title=payload.role_or_title,
        source=payload.source,
        priority=payload.priority,
        status=payload.status,
        search_query_used=payload.search_query_used,
        linkedin_url=payload.linkedin_url,
        email=payload.email,
        notes=payload.notes,
        next_follow_up_at=payload.next_follow_up_at,
    )
    db.add(row)
    db.flush()
    _record_event(
        db,
        contact_id=row.id,
        chat_id=chat_id,
        event_type="created",
        detail=f"status={payload.status}",
    )
    db.commit()
    db.refresh(row)
    return _to_model(row)


def list_contacts(db: Session, chat_id: str) -> list[Contact]:
    stmt = (
        select(models.Contact)
        .where(models.Contact.chat_id == chat_id)
        .order_by(asc(models.Contact.created_at))
    )
    return [_to_model(row) for row in db.scalars(stmt).all()]


def get_contact(db: Session, contact_id: str) -> Contact | None:
    row = db.get(models.Contact, contact_id)
    return _to_model(row) if row else None


def update_contact(db: Session, contact_id: str, payload: ContactUpdate) -> Contact | None:
    row = db.get(models.Contact, contact_id)
    if row is None:
        return None

    changes = payload.model_dump(exclude_unset=True)
    previous_status = row.status
    for field, value in changes.items():
        setattr(row, field, value)

    if "status" in changes and changes["status"] == "contacted" and row.last_contacted_at is None:
        row.last_contacted_at = datetime.now(UTC)

    db.flush()
    if "status" in changes and changes["status"] != previous_status:
        _record_event(
            db,
            contact_id=row.id,
            chat_id=row.chat_id,
            event_type="status_changed",
            detail=f"{previous_status}->{changes['status']}",
        )
    else:
        _record_event(
            db,
            contact_id=row.id,
            chat_id=row.chat_id,
            event_type="updated",
            detail=", ".join(sorted(changes.keys())) or None,
        )
    db.commit()
    db.refresh(row)
    return _to_model(row)


def delete_contact(db: Session, contact_id: str) -> bool:
    row = db.get(models.Contact, contact_id)
    if row is None:
        return False
    db.delete(row)
    db.commit()
    return True


def list_contact_events(db: Session, contact_id: str) -> list[models.ContactEvent]:
    stmt = (
        select(models.ContactEvent)
        .where(models.ContactEvent.contact_id == contact_id)
        .order_by(asc(models.ContactEvent.created_at))
    )
    return list(db.scalars(stmt).all())
