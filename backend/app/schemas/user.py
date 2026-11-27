"""用户相关 Schema。"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.enums import UserRole


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    real_name: str
    student_id: str | None = None
    role: UserRole
    phone: str | None = None
    email: str | None = None
    is_active: bool
    created_at: datetime


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=100)
    real_name: str = Field(min_length=1, max_length=50)
    student_id: str | None = Field(default=None, max_length=30)
    role: UserRole = UserRole.student
    phone: str | None = Field(default=None, max_length=20)
    email: EmailStr | None = None

    @field_validator("username")
    @classmethod
    def username_alnum(cls, v: str) -> str:
        if not v.replace("_", "").isalnum():
            raise ValueError("用户名只能包含字母、数字和下划线")
        return v


class UserUpdate(BaseModel):
    real_name: str | None = Field(default=None, max_length=50)
    student_id: str | None = Field(default=None, max_length=30)
    phone: str | None = Field(default=None, max_length=20)
    email: EmailStr | None = None
    is_active: bool | None = None
    role: UserRole | None = None


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
