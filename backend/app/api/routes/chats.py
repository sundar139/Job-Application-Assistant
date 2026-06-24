from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.chat import ChatCreate, ChatRead, ChatUpdate
from app.models.message import MessageCreate, MessageRead
from app.services.chat_service import (
    create_chat,
    create_message,
    delete_chat,
    get_chat,
    list_chats,
    list_messages,
    update_chat,
)

router = APIRouter(prefix="/api/chats", tags=["chats"])


@router.post("", response_model=ChatRead, status_code=status.HTTP_201_CREATED)
def create_chat_route(payload: ChatCreate, db: Session = Depends(get_db)) -> ChatRead:
    chat = create_chat(db, payload)
    return ChatRead.model_validate(chat)


@router.get("", response_model=list[ChatRead])
def list_chats_route(db: Session = Depends(get_db)) -> list[ChatRead]:
    chats = list_chats(db)
    return [ChatRead.model_validate(chat) for chat in chats]


@router.get("/{chat_id}", response_model=ChatRead)
def get_chat_route(chat_id: str, db: Session = Depends(get_db)) -> ChatRead:
    chat = get_chat(db, chat_id)
    if chat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    return ChatRead.model_validate(chat)


@router.patch("/{chat_id}", response_model=ChatRead)
def update_chat_route(
    chat_id: str,
    payload: ChatUpdate,
    db: Session = Depends(get_db),
) -> ChatRead:
    chat = get_chat(db, chat_id)
    if chat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    updated = update_chat(db, chat, payload)
    return ChatRead.model_validate(updated)


@router.delete("/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chat_route(chat_id: str, db: Session = Depends(get_db)) -> None:
    chat = get_chat(db, chat_id)
    if chat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    delete_chat(db, chat)


@router.post(
    "/{chat_id}/messages",
    response_model=MessageRead,
    status_code=status.HTTP_201_CREATED,
)
def create_message_route(
    chat_id: str,
    payload: MessageCreate,
    db: Session = Depends(get_db),
) -> MessageRead:
    chat = get_chat(db, chat_id)
    if chat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    message = create_message(db, chat_id, payload)
    return MessageRead.model_validate(message)


@router.get("/{chat_id}/messages", response_model=list[MessageRead])
def list_messages_route(chat_id: str, db: Session = Depends(get_db)) -> list[MessageRead]:
    chat = get_chat(db, chat_id)
    if chat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    messages = list_messages(db, chat_id)
    return [MessageRead.model_validate(message) for message in messages]
