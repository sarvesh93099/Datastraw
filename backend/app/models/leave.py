from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    ForeignKey,
    DateTime,
    Enum,
    func
)
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class LeaveStatus(enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class LeaveType(enum.Enum):
    SICK = "SICK"
    CASUAL = "CASUAL"
    EARNED = "EARNED"
    COMP_OFF = "COMP_OFF"
    OTHER = "OTHER"


class Leave(Base):
    __tablename__ = "leaves"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    leave_type = Column(
        Enum(LeaveType),
        nullable=False
    )

    start_date = Column(Date, nullable=False)

    end_date = Column(Date, nullable=False)

    reason = Column(String(500), nullable=True)

    status = Column(
        Enum(LeaveStatus),
        default=LeaveStatus.PENDING,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    employee = relationship(
        "Employee",
        back_populates="leaves"
    )

    def __repr__(self):
        return (
            f"<Leave(employee_id={self.employee_id}, "
            f"start_date={self.start_date}, end_date={self.end_date})>"
        )