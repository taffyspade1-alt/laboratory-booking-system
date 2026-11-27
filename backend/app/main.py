"""FastAPI 应用入口。OpenAPI 文档自动生成于 /docs 与 /openapi.json。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import auth, equipment, labs, reservations, users
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="实验室预约系统 REST API — 学生端 + 管理端。认证方式：Bearer JWT（先调用 /api/auth/login 获取 token）。",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(labs.router, prefix=settings.API_PREFIX)
app.include_router(equipment.router, prefix=settings.API_PREFIX)
app.include_router(reservations.router, prefix=settings.API_PREFIX)
app.include_router(users.router, prefix=settings.API_PREFIX)


@app.get("/health", tags=["系统"], summary="健康检查")
def health():
    return {"status": "ok", "service": settings.PROJECT_NAME}
