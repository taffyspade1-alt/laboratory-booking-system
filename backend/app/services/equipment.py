"""设备管理服务（admin）。"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError, NotFoundError
from app.models.equipment import Equipment
from app.schemas.common import PageResult
from app.schemas.equipment import EquipmentCreate, EquipmentOut, EquipmentUpdate


def list_equipment(db: Session, page: int, page_size: int, lab_id: int | None = None, keyword: str | None = None) -> PageResult[EquipmentOut]:
    q = select(Equipment)
    count_q = select(func.count(Equipment.id))
    if lab_id:
        q = q.where(Equipment.lab_id == lab_id)
        count_q = count_q.where(Equipment.lab_id == lab_id)
    if keyword:
        pattern = f"%{keyword}%"
        cond = (Equipment.name.ilike(pattern)) | (Equipment.code.ilike(pattern))
        q = q.where(cond)
        count_q = count_q.where(cond)
    total = db.execute(count_q).scalar_one()
    rows = db.execute(q.order_by(Equipment.id).offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return PageResult(items=[EquipmentOut.model_validate(r) for r in rows], total=total, page=page, page_size=page_size)


def get_equipment(db: Session, equipment_id: int) -> Equipment:
    eq = db.get(Equipment, equipment_id)
    if not eq:
        raise NotFoundError("设备不存在")
    return eq


def create_equipment(db: Session, data: EquipmentCreate) -> EquipmentOut:
    if data.available_qty > data.quantity:
        raise BusinessError("可用数量不能大于总数")
    if db.execute(select(Equipment).where(Equipment.code == data.code)).scalar_one_or_none():
        raise BusinessError("设备编号已存在")
    eq = Equipment(**data.model_dump())
    db.add(eq)
    db.commit()
    db.refresh(eq)
    return EquipmentOut.model_validate(eq)


def update_equipment(db: Session, equipment_id: int, data: EquipmentUpdate) -> EquipmentOut:
    eq = get_equipment(db, equipment_id)
    payload = data.model_dump(exclude_unset=True)
    quantity = payload.get("quantity", eq.quantity)
    available = payload.get("available_qty", eq.available_qty)
    if available > quantity:
        raise BusinessError("可用数量不能大于总数")
    for field, value in payload.items():
        setattr(eq, field, value)
    db.commit()
    db.refresh(eq)
    return EquipmentOut.model_validate(eq)


def delete_equipment(db: Session, equipment_id: int) -> None:
    eq = get_equipment(db, equipment_id)
    db.delete(eq)
    db.commit()
