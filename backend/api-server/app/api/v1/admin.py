from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.response import BusinessException, ok
from app.core.security import hash_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import UserCreate, UserOut

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
def list_users(
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):
    items = db.query(User).order_by(User.id.asc()).all()
    return ok([UserOut.model_validate(i, from_attributes=True).model_dump(by_alias=True) for i in items])


@router.post("/users")
def create_user(
    body: UserCreate,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):
    if body.role not in {"admin", "hr"}:
        raise BusinessException("角色无效", code=40030)
    if db.query(User).filter(User.username == body.username).first():
        raise BusinessException("用户名已存在", code=40910, http_status=409)
    user = User(
        username=body.username,
        password_hash=hash_password(body.password),
        role=body.role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return ok(UserOut.model_validate(user, from_attributes=True).model_dump(by_alias=True))
