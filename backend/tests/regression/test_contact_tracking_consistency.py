"""Regression: contact tracking keeps status transitions and events consistent."""

from sqlalchemy.orm import Session

from app.models.chat import ChatCreate
from app.models.networking import ContactCreate, ContactUpdate
from app.services.chat_service import create_chat
from app.services.networking.contact_tracker_service import (
    create_contact,
    list_contact_events,
    list_contacts,
    update_contact,
)


def _chat(db: Session) -> str:
    return create_chat(db, ChatCreate(company_name="Pond & Company", job_title="AI Engineer")).id


def test_status_lifecycle_is_tracked(db_session: Session) -> None:
    chat_id = _chat(db_session)
    contact = create_contact(
        db_session,
        chat_id,
        ContactCreate(company="Pond & Company", source="manual_search", status="to_find"),
    )

    for status in ("found", "contacted", "replied", "closed"):
        updated = update_contact(db_session, contact.id, ContactUpdate(status=status))
        assert updated is not None
        assert updated.status == status

    events = list_contact_events(db_session, contact.id)
    status_events = [event for event in events if event.event_type == "status_changed"]
    assert len(status_events) == 4


def test_contacts_are_scoped_per_chat(db_session: Session) -> None:
    chat_a = _chat(db_session)
    chat_b = _chat(db_session)
    create_contact(
        db_session,
        chat_a,
        ContactCreate(company="Pond & Company", source="manual_search"),
    )
    assert len(list_contacts(db_session, chat_a)) == 1
    assert list_contacts(db_session, chat_b) == []


def test_contacted_status_sets_last_contacted(db_session: Session) -> None:
    chat_id = _chat(db_session)
    contact = create_contact(
        db_session,
        chat_id,
        ContactCreate(company="Pond & Company", source="manual_search"),
    )
    assert contact.last_contacted_at is None
    updated = update_contact(db_session, contact.id, ContactUpdate(status="contacted"))
    assert updated is not None
    assert updated.last_contacted_at is not None
