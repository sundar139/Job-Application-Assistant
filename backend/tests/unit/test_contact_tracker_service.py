import pytest
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.models.chat import ChatCreate
from app.models.networking import ContactCreate, ContactUpdate
from app.services.chat_service import create_chat
from app.services.networking.contact_tracker_service import (
    create_contact,
    delete_contact,
    get_contact,
    list_contact_events,
    list_contacts,
    update_contact,
)


def _chat(db: Session) -> str:
    return create_chat(db, ChatCreate(company_name="Pond & Company", job_title="AI Engineer")).id


def _payload(**overrides) -> ContactCreate:
    defaults = dict(
        name=None,
        company="Pond & Company",
        role_or_title="Recruiter",
        source="manual_search",
        priority="high",
        status="to_find",
        search_query_used='site:linkedin.com/in "Pond & Company" "Recruiter"',
    )
    defaults.update(overrides)
    return ContactCreate(**defaults)


def test_create_and_list_contact(db_session: Session) -> None:
    chat_id = _chat(db_session)
    contact = create_contact(db_session, chat_id, _payload())
    assert contact.id is not None
    assert contact.company == "Pond & Company"
    contacts = list_contacts(db_session, chat_id)
    assert len(contacts) == 1
    assert contacts[0].id == contact.id


def test_update_contact_status(db_session: Session) -> None:
    chat_id = _chat(db_session)
    contact = create_contact(db_session, chat_id, _payload())
    updated = update_contact(
        db_session, contact.id, ContactUpdate(status="contacted")
    )
    assert updated is not None
    assert updated.status == "contacted"
    assert updated.last_contacted_at is not None


def test_add_notes_and_follow_up(db_session: Session) -> None:
    chat_id = _chat(db_session)
    contact = create_contact(db_session, chat_id, _payload())
    updated = update_contact(
        db_session,
        contact.id,
        ContactUpdate(notes="Left a message", next_follow_up_at="2026-07-01T09:00:00Z"),
    )
    assert updated is not None
    assert updated.notes == "Left a message"
    assert updated.next_follow_up_at is not None


def test_delete_contact(db_session: Session) -> None:
    chat_id = _chat(db_session)
    contact = create_contact(db_session, chat_id, _payload())
    assert delete_contact(db_session, contact.id) is True
    assert get_contact(db_session, contact.id) is None
    assert delete_contact(db_session, contact.id) is False


def test_status_change_records_event(db_session: Session) -> None:
    chat_id = _chat(db_session)
    contact = create_contact(db_session, chat_id, _payload())
    update_contact(db_session, contact.id, ContactUpdate(status="contacted"))
    events = list_contact_events(db_session, contact.id)
    types = [event.event_type for event in events]
    assert "created" in types
    assert "status_changed" in types


def test_invalid_status_fails_cleanly() -> None:
    with pytest.raises(ValidationError):
        ContactUpdate(status="not_a_real_status")


def test_create_contact_requires_existing_chat(db_session: Session) -> None:
    with pytest.raises(ValueError):
        create_contact(db_session, "missing-chat", _payload())
