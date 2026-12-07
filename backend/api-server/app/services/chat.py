from sqlalchemy.orm import Session

from app.adapters.llm import LLMAdapter
from app.core.response import BusinessException
from app.models.chat import ChatMessage, ChatSession
from app.services.intent import classify_intent, scope_refusal_reply
from app.services.search import build_follow_ups, hybrid_search, normalize_criteria


def create_session(db: Session, user_id: int, title: str = "新会话") -> ChatSession:
    session = ChatSession(user_id=user_id, title=title)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def list_sessions(db: Session, user_id: int) -> list[ChatSession]:
    return (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user_id)
        .order_by(ChatSession.updated_at.desc())
        .all()
    )


def get_session(db: Session, session_id: int, user_id: int) -> ChatSession:
    session = db.get(ChatSession, session_id)
    if not session or session.user_id != user_id:
        raise BusinessException("会话不存在", code=40401, http_status=404)
    return session


def list_messages(db: Session, session_id: int, user_id: int) -> list[ChatMessage]:
    get_session(db, session_id, user_id)
    return (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.id.asc())
        .all()
    )


async def send_message(db: Session, session_id: int, user_id: int, content: str) -> ChatMessage:
    session = get_session(db, session_id, user_id)
    text = (content or "").strip()
    user_msg = ChatMessage(session_id=session.id, role="user", content=text)
    db.add(user_msg)
    db.commit()

    llm = LLMAdapter()
    intent = await classify_intent(text, llm)
    criteria = None
    follow_ups = None
    if intent != "resume_search":
        reply = scope_refusal_reply()
        matches: list = []
    else:
        matches, filters = await hybrid_search(db, text)
        criteria = normalize_criteria(filters)
        follow_ups = build_follow_ups(filters, matches)
        reply = await llm.summarize_matches(text, matches)

    assistant = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=reply,
        matches=matches,
        criteria=criteria,
        follow_ups=follow_ups,
    )
    db.add(assistant)
    if session.title == "新会话":
        session.title = text[:40] if intent == "resume_search" else "简历查询"
    db.commit()
    db.refresh(assistant)
    return assistant
