"""认证路由：登录、注册、当前用户。"""
from fastapi import APIRouter

from app.api.deps import CurrentUser, DbDep
from app.schemas.user import LoginRequest, TokenResponse, UserCreate, UserOut
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login", response_model=TokenResponse, summary="用户登录")
def login(login_data: LoginRequest, db: DbDep):
    return auth_service.authenticate(db, login_data)


@router.post("/register", response_model=UserOut, summary="注册学生账号")
def register(data: UserCreate, db: DbDep):
    return auth_service.register(db, data)


@router.get("/me", response_model=UserOut, summary="获取当前用户信息")
def me(current_user: CurrentUser):
    return UserOut.model_validate(current_user)
