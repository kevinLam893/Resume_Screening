from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.response import BusinessException
from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    db: Annotated[Session, Depends(get_db)],
    cred: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
    if not cred:
        raise BusinessException("未登录", code=40100, http_status=401)
    try:
        payload = decode_token(cred.credentials)
    except ValueError as exc:
        raise BusinessException("令牌无效", code=40101, http_status=401) from exc
    user_id = payload.get("uid")
    user = db.get(User, int(user_id)) if user_id is not None else None
    if not user or not user.is_active:
        raise BusinessException("用户不可用", code=40102, http_status=401)
    return user


def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != "admin":
        raise BusinessException("需要管理员权限", code=40300, http_status=403)
    return user
