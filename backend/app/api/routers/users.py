"""用户管理路由（admin）。"""
from fastapi import APIRouter, Query

from app.api.deps import AdminUser, DbDep
from app.models.enums import UserRole
from app.schemas.common import PageResult
from app.schemas.user import UserCreate, UserOut, UserUpdate
from app.services import user as user_service

router = APIRouter(prefix="/users", tags=["用户管理"])


@router.get("", response_model=PageResult[UserOut], summary="[管理员] 用户列表")
def list_users(
    db: DbDep,
    _: AdminUser,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    role: UserRole | None = None,
    keyword: str | None = None,
):
    return user_service.list_users(db, page, page_size, role, keyword)


@router.post("", response_model=UserOut, summary="[管理员] 新建用户")
def create_user(data: UserCreate, db: DbDep, _: AdminUser):
    return user_service.create_user(db, data)


@router.put("/{user_id}", response_model=UserOut, summary="[管理员] 更新用户")
def update_user(user_id: int, data: UserUpdate, db: DbDep, _: AdminUser):
    return user_service.update_user(db, user_id, data)


@router.delete("/{user_id}", summary="[管理员] 删除用户")
def delete_user(user_id: int, db: DbDep, _: AdminUser):
    user_service.delete_user(db, user_id)
    return {"message": "删除成功"}
