from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db import models
from app.models.chat import ChatCreate, ChatUpdate
from app.models.message import MessageCreate


def create_chat(db: Session, payload: ChatCreate) -> models.Chat:
    chat = models.Chat(
        company_name=payload.company_name,
        job_title=payload.job_title,
        notes=payload.notes,
        status="draft",
    )
    db.add(chat)
    db.commit()
    db.refresh(chat)
    return chat


def list_chats(db: Session) -> list[models.Chat]:
    stmt = select(models.Chat).order_by(desc(models.Chat.created_at))
    return list(db.scalars(stmt).all())


def get_chat(db: Session, chat_id: str) -> models.Chat | None:
    return db.get(models.Chat, chat_id)


def update_chat(db: Session, chat: models.Chat, payload: ChatUpdate) -> models.Chat:
    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(chat, field, value)
    db.commit()
    db.refresh(chat)
    return chat


def delete_chat(db: Session, chat: models.Chat) -> None:
    db.delete(chat)
    db.commit()


def create_message(db: Session, chat_id: str, payload: MessageCreate) -> models.Message:
    message = models.Message(chat_id=chat_id, role=payload.role, content=payload.content)
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def list_messages(db: Session, chat_id: str) -> list[models.Message]:
    stmt = (
        select(models.Message)
        .where(models.Message.chat_id == chat_id)
        .order_by(models.Message.created_at.asc())
    )
    return list(db.scalars(stmt).all())
