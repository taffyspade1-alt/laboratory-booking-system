"""实验室路由：学生浏览/详情，管理员增删改。"""
from fastapi import APIRouter, Query

from app.api.deps import AdminUser, CurrentUser, DbDep
from app.models.enums import LabStatus
from app.schemas.common import PageResult
from app.schemas.lab import LabCreate, LabDetailOut, LabOut, LabUpdate
from app.services import lab as lab_service

router = APIRouter(prefix="/labs", tags=["实验室"])


@router.get("", response_model=PageResult[LabOut], summary="实验室列表（分页/筛选）")
def list_labs(
    db: DbDep,
    _: CurrentUser,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: LabStatus | None = None,
    keyword: str | None = None,
):
    return lab_service.list_labs(db, page, page_size, status, keyword)


@router.get("/{lab_id}", response_model=LabDetailOut, summary="实验室详情（含设备）")
def get_lab_detail(lab_id: int, db: DbDep, _: CurrentUser):
    return lab_service.get_lab_detail(db, lab_id)


@router.post("", response_model=LabOut, summary="[管理员] 新建实验室")
def create_lab(data: LabCreate, db: DbDep, _: AdminUser):
    return lab_service.create_lab(db, data)


@router.put("/{lab_id}", response_model=LabOut, summary="[管理员] 更新实验室")
def update_lab(lab_id: int, data: LabUpdate, db: DbDep, _: AdminUser):
    return lab_service.update_lab(db, lab_id, data)


@router.delete("/{lab_id}", summary="[管理员] 删除实验室")
def delete_lab(lab_id: int, db: DbDep, _: AdminUser):
    lab_service.delete_lab(db, lab_id)
    return {"message": "删除成功"}
