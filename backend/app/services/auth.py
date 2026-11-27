"""认证服务。"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError, ForbiddenError, UnauthorizedError
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User
from app.models.enums import UserRole
from app.schemas.user import LoginRequest, TokenResponse, UserCreate, UserOut


def authenticate(db: Session, login: LoginRequest) -> TokenResponse:
    user = db.execute(select(User).where(User.username == login.username)).scalar_one_or_none()
    if not user or not verify_password(login.password, user.password_hash):
        raise UnauthorizedError("用户名或密码错误")
    if not user.is_active:
        raise ForbiddenError("账号已被禁用")
    token = create_access_token(user.id, {"role": user.role.value})
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


def register(db: Session, data: UserCreate) -> UserOut:
    if db.execute(select(User).where(User.username == data.username)).scalar_one_or_none():
        raise BusinessError("用户名已存在")
    if data.student_id and db.execute(select(User).where(User.student_id == data.student_id)).scalar_one_or_none():
        raise BusinessError("学号已存在")
    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        real_name=data.real_name,
        student_id=data.student_id,
        role=data.role,
        phone=data.phone,
        email=data.email,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)
