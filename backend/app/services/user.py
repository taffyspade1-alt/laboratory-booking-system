"""用户管理服务（admin）。"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError, NotFoundError
from app.core.security import hash_password
from app.models.user import User
from app.models.enums import UserRole
from app.schemas.common import PageResult
from app.schemas.user import UserCreate, UserOut, UserUpdate


def list_users(db: Session, page: int, page_size: int, role: UserRole | None = None, keyword: str | None = None) -> PageResult[UserOut]:
    q = select(User)
    count_q = select(func.count(User.id))
    if role:
        q = q.where(User.role == role)
        count_q = count_q.where(User.role == role)
    if keyword:
        pattern = f"%{keyword}%"
        cond = (User.username.ilike(pattern)) | (User.real_name.ilike(pattern)) | (User.student_id.ilike(pattern))
        q = q.where(cond)
        count_q = count_q.where(cond)
    total = db.execute(count_q).scalar_one()
    rows = db.execute(q.order_by(User.id).offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return PageResult(items=[UserOut.model_validate(r) for r in rows], total=total, page=page, page_size=page_size)


def get_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if not user:
        raise NotFoundError("用户不存在")
    return user


def create_user(db: Session, data: UserCreate) -> UserOut:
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


def update_user(db: Session, user_id: int, data: UserUpdate) -> UserOut:
    user = get_user(db, user_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


def delete_user(db: Session, user_id: int) -> None:
    user = get_user(db, user_id)
    if user.role == UserRole.admin:
        raise BusinessError("不允许删除管理员账号")
    has_active = db.execute(
        select(func.count()).select_from(
            select(1).where(user_reservations_condition(user_id)).subquery()
        )
    ).scalar_one()
    if has_active:
        raise BusinessError("该用户存在关联预约，不能删除")
    db.delete(user)
    db.commit()


def user_reservations_condition(user_id: int):
    from app.models.reservation import Reservation
    return Reservation.user_id == user_id
