"""预约路由：学生端 + 管理端。"""
from datetime import date

from fastapi import APIRouter, Query

from app.api.deps import AdminUser, CurrentUser, DbDep
from app.models.enums import ReservationStatus
from app.schemas.common import PageResult
from app.schemas.reservation import ReservationCreate, ReservationDetailOut, ReservationReview
from app.services import reservation as reservation_service

router = APIRouter(prefix="/reservations", tags=["预约"])


# ---------- 学生端 ----------
@router.post("", response_model=ReservationDetailOut, summary="[学生] 提交预约")
def create_reservation(data: ReservationCreate, db: DbDep, current_user: CurrentUser):
    return reservation_service.create(db, current_user.id, data)


@router.get("/mine", response_model=PageResult[ReservationDetailOut], summary="[学生] 我的预约")
def my_reservations(
    db: DbDep,
    current_user: CurrentUser,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: ReservationStatus | None = None,
):
    return reservation_service.list_mine(db, current_user.id, page, page_size, status)


@router.post("/{reservation_id}/cancel", response_model=ReservationDetailOut, summary="[学生] 取消预约")
def cancel_reservation(reservation_id: int, db: DbDep, current_user: CurrentUser):
    return reservation_service.cancel(db, current_user.id, reservation_id)


# ---------- 管理端 ----------
@router.get("", response_model=PageResult[ReservationDetailOut], summary="[管理员] 全部预约")
def all_reservations(
    db: DbDep,
    _: AdminUser,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: ReservationStatus | None = None,
    lab_id: int | None = None,
    reserve_date: date | None = None,
):
    return reservation_service.list_all(db, page, page_size, status, lab_id, reserve_date)


@router.post("/{reservation_id}/review", response_model=ReservationDetailOut, summary="[管理员] 审核预约")
def review_reservation(reservation_id: int, data: ReservationReview, db: DbDep, admin: AdminUser):
    return reservation_service.review(db, reservation_id, admin.id, data)


@router.post("/{reservation_id}/complete", response_model=ReservationDetailOut, summary="[管理员] 标记完成")
def complete_reservation(reservation_id: int, db: DbDep, _: AdminUser):
    return reservation_service.complete(db, reservation_id)


@router.post("/{reservation_id}/admin-cancel", response_model=ReservationDetailOut, summary="[管理员] 取消预约")
def admin_cancel_reservation(reservation_id: int, db: DbDep, admin: AdminUser):
    return reservation_service.cancel(db, admin.id, reservation_id, is_admin=True)
