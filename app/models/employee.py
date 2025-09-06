from sqlalchemy import Column, String, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime
from sqlalchemy.orm import relationship
import enum

from app.db.base_class import Base


class EmployeePositionEnum(str, enum.Enum):
    warehouse = "warehouse"
    delivery = "delivery"
    supervisor = "supervisor"


class Employee(Base):
    """Employee profile - extends User with employee-specific information"""
    __tablename__ = "employees"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), primary_key=True)
    employee_id = Column(String(50), nullable=True)
    shift = Column(String(50), nullable=True)  # morning, afternoon, night
    position = Column(Enum(EmployeePositionEnum, name='employee_position_enum'), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship to User
    user = relationship("User", back_populates="employee_profile")