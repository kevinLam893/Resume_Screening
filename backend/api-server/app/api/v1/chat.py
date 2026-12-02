from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.response import ok
from app.db.session import get_db
from app.models.user import User
from app.schemas.chat import ChatMessageOut, ChatSendRequest, ChatSessionOut
from app.services import chat as chat_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.get("/sessions")
def sessions(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    items = chat_service.list_sessions(db, user.id)
    return ok([ChatSessionOut.model_validate(i, from_attributes=True).model_dump(by_alias=True) for i in items])


@router.post("/sessions")
def create_session(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    session = chat_service.create_session(db, user.id)
    return ok(ChatSessionOut.model_validate(session, from_attributes=True).model_dump(by_alias=True))


@router.get("/sessions/{session_id}/messages")
def messages(
    session_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    items = chat_service.list_messages(db, session_id, user.id)
    return ok([ChatMessageOut.model_validate(i, from_attributes=True).model_dump(by_alias=True) for i in items])


@router.post("/sessions/{session_id}/messages")
async def send(
    session_id: int,
    body: ChatSendRequest,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    msg = await chat_service.send_message(db, session_id, user.id, body.content.strip())
    return ok(ChatMessageOut.model_validate(msg, from_attributes=True).model_dump(by_alias=True))
