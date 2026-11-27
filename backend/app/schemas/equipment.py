"""设备相关 Schema。"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import EquipmentStatus


class EquipmentBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    code: str = Field(min_length=1, max_length=50)
    model: str | None = Field(default=None, max_length=100)
    quantity: int = Field(default=1, gt=0, le=10000)
    available_qty: int = Field(default=1, ge=0)
    status: EquipmentStatus = EquipmentStatus.normal
    description: str | None = None


class EquipmentCreate(EquipmentBase):
    lab_id: int = Field(gt=0)


class EquipmentUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=100)
    model: str | None = Field(default=None, max_length=100)
    quantity: int | None = Field(default=None, gt=0)
    available_qty: int | None = Field(default=None, ge=0)
    status: EquipmentStatus | None = None
    description: str | None = None


class EquipmentOut(EquipmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    lab_id: int
    created_at: datetime
