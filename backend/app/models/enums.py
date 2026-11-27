"""业务枚举：与数据库 init.sql 中的 ENUM 类型保持一致。"""
from enum import Enum


class UserRole(str, Enum):
    student = "student"
    admin = "admin"


class LabStatus(str, Enum):
    available = "available"
    maintenance = "maintenance"
    closed = "closed"


class EquipmentStatus(str, Enum):
    normal = "normal"
    damaged = "damaged"
    maintenance = "maintenance"


class ReservationStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    cancelled = "cancelled"
    completed = "completed"
