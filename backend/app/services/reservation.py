"""预约服务：核心业务规则实现。

规则清单：
1. 时段冲突：同一实验室同一天、时间区间重叠、状态为 pending/approved 的预约互斥
2. 容量校验：预约人数不超过实验室容量
3. 设备数量校验：预约人数不超过实验室可用设备最小数量（至少满足的设备约束）
4. 状态流转：pending -> approved/rejected；approved -> completed/cancelled；pending -> cancelled
5. 取消释放时段：取消后状态变为 cancelled，不再参与冲突校验
6. 审核留痕：记录 review_comment / reviewed_by / reviewed_at
"""
from datetime import date, datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError, ForbiddenError, NotFoundError
from app.models.enums import LabStatus, ReservationStatus, UserRole
from app.models.lab import Lab
from app.models.reservation import Reservation
from app.models.user import User
from app.schemas.common import PageResult
from app.schemas.reservation import ReservationCreate, ReservationDetailOut, ReservationOut, ReservationReview
from app.services.lab import check_slot_available


def _detail(db: Session, r: Reservation) -> ReservationDetailOut:
    out = ReservationDetailOut.model_validate(r)
    lab = db.get(Lab, r.lab_id)
    user = db.get(User, r.user_id)
    out.lab_name = lab.name if lab else None
    out.lab_location = lab.location if lab else None
    out.username = user.username if user else None
    out.real_name = user.real_name if user else None
    return out


def list_mine(db: Session, user_id: int, page: int, page_size: int, status: ReservationStatus | None = None) -> PageResult[ReservationDetailOut]:
    q = select(Reservation).where(Reservation.user_id == user_id)
    cq = select(func.count(Reservation.id)).where(Reservation.user_id == user_id)
    if status:
        q = q.where(Reservation.status == status)
        cq = cq.where(Reservation.status == status)
    total = db.execute(cq).scalar_one()
    rows = db.execute(q.order_by(Reservation.reserve_date.desc(), Reservation.id.desc()).offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return PageResult(items=[_detail(db, r) for r in rows], total=total, page=page, page_size=page_size)


def list_all(db: Session, page: int, page_size: int, status: ReservationStatus | None = None, lab_id: int | None = None, reserve_date: date | None = None) -> PageResult[ReservationDetailOut]:
    q, cq = select(Reservation), select(func.count(Reservation.id))
    conditions = []
    if status:
        conditions.append(Reservation.status == status)
    if lab_id:
        conditions.append(Reservation.lab_id == lab_id)
    if reserve_date:
        conditions.append(Reservation.reserve_date == reserve_date)
    for c in conditions:
        q = q.where(c)
        cq = cq.where(c)
    total = db.execute(cq).scalar_one()
    rows = db.execute(q.order_by(Reservation.reserve_date.desc(), Reservation.id.desc()).offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return PageResult(items=[_detail(db, r) for r in rows], total=total, page=page, page_size=page_size)


def create(db: Session, user_id: int, data: ReservationCreate) -> ReservationDetailOut:
    lab = db.get(Lab, data.lab_id)
    if not lab:
        raise NotFoundError("实验室不存在")
    if lab.status != LabStatus.available:
        raise BusinessError("实验室当前不可预约")
    if data.reserve_date < date.today():
        raise BusinessError("不能预约过去的日期")
    if data.start_time < lab.open_time or data.end_time > lab.close_time:
        raise BusinessError(f"预约时段需在开放时间内（{lab.open_time.strftime('%H:%M')}-{lab.close_time.strftime('%H:%M')}）")

    # 容量校验
    if data.attendee_count > lab.capacity:
        raise BusinessError(f"预约人数超过实验室容量（上限 {lab.capacity} 人）")

    # 设备数量校验：实验室任一设备可用数量不足则拒绝（保证每人可用一台关键设备）
    from app.models.equipment import Equipment
    min_available = db.execute(
        select(func.min(Equipment.available_qty)).where(Equipment.lab_id == lab.id, Equipment.status == "normal")
    ).scalar()
    if min_available is not None and data.attendee_count > min_available:
        raise BusinessError(f"预约人数超过可用设备数量（上限 {min_available} 台）")

    # 时段冲突校验
    check_slot_available(db, lab.id, data.reserve_date, data.start_time, data.end_time)

    r = Reservation(
        user_id=user_id,
        lab_id=data.lab_id,
        reserve_date=data.reserve_date,
        start_time=data.start_time,
        end_time=data.end_time,
        attendee_count=data.attendee_count,
        purpose=data.purpose,
        status=ReservationStatus.pending,
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return _detail(db, r)


def get(db: Session, reservation_id: int) -> Reservation:
    r = db.get(Reservation, reservation_id)
    if not r:
        raise NotFoundError("预约记录不存在")
    return r


def cancel(db: Session, user_id: int, reservation_id: int, is_admin: bool = False) -> ReservationDetailOut:
    r = get(db, reservation_id)
    if not is_admin and r.user_id != user_id:
        raise ForbiddenError("只能取消本人的预约")
    if r.status in (ReservationStatus.cancelled, ReservationStatus.rejected, ReservationStatus.completed):
        raise BusinessError(f"当前状态（{r.status.value}）不允许取消")
    # 取消后时段自动释放：状态不再计入冲突校验
    r.status = ReservationStatus.cancelled
    r.review_comment = (r.review_comment or "") + " [用户取消]" if not is_admin else (r.review_comment or "") + " [管理员取消]"
    db.commit()
    db.refresh(r)
    return _detail(db, r)


def review(db: Session, reservation_id: int, reviewer_id: int, data: ReservationReview) -> ReservationDetailOut:
    r = get(db, reservation_id)
    if r.status != ReservationStatus.pending:
        raise BusinessError("只有待审核的预约可以审核")
    if data.action == "approve":
        # 审核时再次校验冲突，防止审核前时段被占用
        check_slot_available(db, r.lab_id, r.reserve_date, r.start_time, r.end_time, exclude_id=r.id)
        r.status = ReservationStatus.approved
        if not data.comment:
            data.comment = "审核通过"
    else:
        r.status = ReservationStatus.rejected
        if not data.comment:
            data.comment = "审核拒绝"
    r.review_comment = data.comment
    r.reviewed_by = reviewer_id
    r.reviewed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()
    db.refresh(r)
    return _detail(db, r)


def complete(db: Session, reservation_id: int) -> ReservationDetailOut:
    r = get(db, reservation_id)
    if r.status != ReservationStatus.approved:
        raise BusinessError("只有已通过的预约可以标记为完成")
    r.status = ReservationStatus.completed
    db.commit()
    db.refresh(r)
    return _detail(db, r)
