
from sqlalchemy import (
    Column,
    Integer,
    Date,
    String,
    DateTime,
    ForeignKey,
    Enum,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import relationship
import enum

from app.database import Base


class DailyStatus(enum.Enum):
    WORK = "WORK"
    OFF = "OFF"
    LEAVE = "LEAVE"
    HOLIDAY = "HOLIDAY"


class EmployeeDailySchedule(Base):
    __tablename__ = "employee_daily_schedules"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "schedule_date",
            name="unique_employee_daily_schedule"
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    schedule_date = Column(
        Date,
        nullable=False
    )

    status = Column(
        Enum(DailyStatus),
        default=DailyStatus.WORK,
        nullable=False
    )

    notes = Column(String(500), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    employee = relationship("Employee")
