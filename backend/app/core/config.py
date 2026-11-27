"""应用配置：从环境变量 / .env 读取，支持本地与容器两种运行方式。"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # 数据库：本地默认连宿主机 PostgreSQL；Compose 中由环境变量覆盖为 postgres:5432
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/lab_reservation"

    # JWT
    SECRET_KEY: str = "lab-reservation-dev-secret-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 12

    # 服务
    API_PREFIX: str = "/api"
    PROJECT_NAME: str = "实验室预约系统"
    CORS_ORIGINS: list[str] = ["http://localhost", "http://localhost:5173", "http://127.0.0.1:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
