from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.response import BusinessException, ok
from app.core.security import create_access_token, verify_password
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(body: LoginRequest, db: Annotated[Session, Depends(get_db)]):
    user = db.query(User).filter(User.username == body.username).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise BusinessException("用户名或密码错误", code=40110, http_status=401)
    token = create_access_token(subject=user.username, extra={"uid": user.id, "role": user.role})
    data = LoginResponse(
        accessToken=token,
        user=UserOut.model_validate(user, from_attributes=True),
    )
    return ok(data.model_dump(by_alias=True))


@router.get("/me")
def me(user: Annotated[User, Depends(get_current_user)]):
    return ok(UserOut.model_validate(user, from_attributes=True).model_dump(by_alias=True))
