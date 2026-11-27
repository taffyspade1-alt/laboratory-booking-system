"""实验室相关 Schema。"""
from datetime import datetime, time

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import LabStatus
from app.schemas.equipment import EquipmentOut


class LabBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    code: str = Field(min_length=1, max_length=30)
    location: str = Field(min_length=1, max_length=100)
    capacity: int = Field(gt=0, le=10000)
    description: str | None = None
    status: LabStatus = LabStatus.available
    open_time: time = time(8, 0)
    close_time: time = time(22, 0)


class LabCreate(LabBase):
    pass


class LabUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=100)
    code: str | None = Field(default=None, max_length=30)
    location: str | None = Field(default=None, max_length=100)
    capacity: int | None = Field(default=None, gt=0, le=10000)
    description: str | None = None
    status: LabStatus | None = None
    open_time: time | None = None
    close_time: time | None = None


class LabOut(LabBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    equipment_count: int = 0


class LabDetailOut(LabOut):
    equipment: list[EquipmentOut] = Field(default_factory=list)
