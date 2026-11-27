"""实验室管理服务。"""
from datetime import date, time

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import BusinessError, NotFoundError
from app.models.equipment import Equipment
from app.models.lab import Lab
from app.models.enums import LabStatus, ReservationStatus
from app.models.reservation import Reservation
from app.schemas.common import PageResult
from app.schemas.lab import LabCreate, LabDetailOut, LabOut, LabUpdate


def _lab_with_count(db: Session, lab: Lab) -> LabOut:
    out = LabOut.model_validate(lab)
    out.equipment_count = db.execute(
        select(func.count(Equipment.id)).where(Equipment.lab_id == lab.id)
    ).scalar_one()
    return out


def list_labs(db: Session, page: int, page_size: int, status: LabStatus | None = None, keyword: str | None = None) -> PageResult[LabOut]:
    q = select(Lab)
    count_q = select(func.count(Lab.id))
    if status:
        q = q.where(Lab.status == status)
        count_q = count_q.where(Lab.status == status)
    if keyword:
        pattern = f"%{keyword}%"
        cond = (Lab.name.ilike(pattern)) | (Lab.code.ilike(pattern)) | (Lab.location.ilike(pattern))
        q = q.where(cond)
        count_q = count_q.where(cond)
    total = db.execute(count_q).scalar_one()
    rows = db.execute(q.order_by(Lab.id).offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return PageResult(items=[_lab_with_count(db, r) for r in rows], total=total, page=page, page_size=page_size)


def get_lab(db: Session, lab_id: int) -> Lab:
    lab = db.get(Lab, lab_id)
    if not lab:
        raise NotFoundError("实验室不存在")
    return lab


def get_lab_detail(db: Session, lab_id: int) -> LabDetailOut:
    lab = db.execute(
        select(Lab).where(Lab.id == lab_id).options(selectinload(Lab.equipment))
    ).scalar_one_or_none()
    if not lab:
        raise NotFoundError("实验室不存在")
    out = LabDetailOut.model_validate(lab)
    out.equipment_count = len(lab.equipment)
    return out


def create_lab(db: Session, data: LabCreate) -> LabOut:
    if data.close_time <= data.open_time:
        raise BusinessError("闭馆时间必须晚于开放时间")
    if db.execute(select(Lab).where(Lab.code == data.code)).scalar_one_or_none():
        raise BusinessError("实验室编号已存在")
    lab = Lab(**data.model_dump())
    db.add(lab)
    db.commit()
    db.refresh(lab)
    return _lab_with_count(db, lab)


def update_lab(db: Session, lab_id: int, data: LabUpdate) -> LabOut:
    lab = get_lab(db, lab_id)
    payload = data.model_dump(exclude_unset=True)
    new_open = payload.get("open_time", lab.open_time)
    new_close = payload.get("close_time", lab.close_time)
    if new_close <= new_open:
        raise BusinessError("闭馆时间必须晚于开放时间")
    if "code" in payload and payload["code"] != lab.code:
        if db.execute(select(Lab).where(Lab.code == payload["code"])).scalar_one_or_none():
            raise BusinessError("实验室编号已存在")
    for field, value in payload.items():
        setattr(lab, field, value)
    db.commit()
    db.refresh(lab)
    return _lab_with_count(db, lab)


def delete_lab(db: Session, lab_id: int) -> None:
    lab = get_lab(db, lab_id)
    active = db.execute(
        select(func.count(Reservation.id)).where(
            Reservation.lab_id == lab_id,
            Reservation.status.in_([ReservationStatus.pending, ReservationStatus.approved]),
        )
    ).scalar_one()
    if active:
        raise BusinessError("该实验室存在有效预约，不能删除")
    db.delete(lab)
    db.commit()


def check_slot_available(db: Session, lab_id: int, reserve_date: date, start: time, end: time, exclude_id: int | None = None) -> None:
    """时段冲突校验：同一实验室同一天，时间区间重叠且状态有效的预约不允许。"""
    q = select(Reservation.id).where(
        Reservation.lab_id == lab_id,
        Reservation.reserve_date == reserve_date,
        Reservation.status.in_([ReservationStatus.pending, ReservationStatus.approved]),
        Reservation.start_time < end,
        Reservation.end_time > start,
    )
    if exclude_id:
        q = q.where(Reservation.id != exclude_id)
    if db.execute(q.limit(1)).scalar_one_or_none():
        raise BusinessError("该实验室在所选时段已被占用，请选择其他时段")
