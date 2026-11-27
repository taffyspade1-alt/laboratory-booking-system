"""设备路由：管理员维护。"""
from fastapi import APIRouter, Query

from app.api.deps import AdminUser, DbDep
from app.schemas.common import PageResult
from app.schemas.equipment import EquipmentCreate, EquipmentOut, EquipmentUpdate
from app.services import equipment as equipment_service

router = APIRouter(prefix="/equipment", tags=["设备"])


@router.get("", response_model=PageResult[EquipmentOut], summary="[管理员] 设备列表")
def list_equipment(
    db: DbDep,
    _: AdminUser,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    lab_id: int | None = None,
    keyword: str | None = None,
):
    return equipment_service.list_equipment(db, page, page_size, lab_id, keyword)


@router.post("", response_model=EquipmentOut, summary="[管理员] 新建设备")
def create_equipment(data: EquipmentCreate, db: DbDep, _: AdminUser):
    return equipment_service.create_equipment(db, data)


@router.put("/{equipment_id}", response_model=EquipmentOut, summary="[管理员] 更新设备")
def update_equipment(equipment_id: int, data: EquipmentUpdate, db: DbDep, _: AdminUser):
    return equipment_service.update_equipment(db, equipment_id, data)


@router.delete("/{equipment_id}", summary="[管理员] 删除设备")
def delete_equipment(equipment_id: int, db: DbDep, _: AdminUser):
    equipment_service.delete_equipment(db, equipment_id)
    return {"message": "删除成功"}
