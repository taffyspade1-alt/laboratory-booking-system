"""实验室 ORM 模型。"""
from datetime import datetime, time

from sqlalchemy import Enum, Integer, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import LabStatus


class Lab(Base):
    __tablename__ = "labs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    location: Mapped[str] = mapped_column(String(100), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[LabStatus] = mapped_column(Enum(LabStatus, name="lab_status", create_type=False), default=LabStatus.available, nullable=False, index=True)
    open_time: Mapped[time] = mapped_column(Time, default=time(8, 0), nullable=False)
    close_time: Mapped[time] = mapped_column(Time, default=time(22, 0), nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.now, onupdate=datetime.now)

    equipment: Mapped[list["Equipment"]] = relationship("Equipment", back_populates="lab", cascade="all, delete-orphan")  # noqa: F821
    reservations: Mapped[list["Reservation"]] = relationship("Reservation", back_populates="lab")  # noqa: F821
