"""预约相关 Schema。"""
from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import ReservationStatus


class ReservationCreate(BaseModel):
    lab_id: int = Field(gt=0)
    reserve_date: date
    start_time: time
    end_time: time
    attendee_count: int = Field(default=1, gt=0)
    purpose: str = Field(min_length=1, max_length=255)

    @model_validator(mode="after")
    def check_time(self):
        if self.end_time <= self.start_time:
            raise ValueError("结束时间必须晚于开始时间")
        return self


class ReservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    lab_id: int
    reserve_date: date
    start_time: time
    end_time: time
    attendee_count: int
    purpose: str
    status: ReservationStatus
    review_comment: str | None = None
    reviewed_by: int | None = None
    reviewed_at: datetime | None = None
    created_at: datetime


class ReservationDetailOut(ReservationOut):
    lab_name: str | None = None
    lab_location: str | None = None
    username: str | None = None
    real_name: str | None = None


class ReservationReview(BaseModel):
    action: str = Field(pattern="^(approve|reject)$")
    comment: str | None = Field(default=None, max_length=500)


class ReservationQuery(BaseModel):
    status: ReservationStatus | None = None
    lab_id: int | None = None
    reserve_date: date | None = None
