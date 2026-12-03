
from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    ForeignKey,
    DateTime,
    Enum,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import relationship
import enum

from app.database import Base


class RosterStatus(enum.Enum):
    WORK = "WORK"
    OFF = "OFF"
    LEAVE = "LEAVE"
    HOLIDAY = "HOLIDAY"


class RosterEntry(Base):
    __tablename__ = "roster_entries"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "roster_date",
            name="unique_employee_daily_roster"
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

    brand_id = Column(
        Integer,
        ForeignKey("brands.id"),
        nullable=True
    )

    process_id = Column(
        Integer,
        ForeignKey("processes.id"),
        nullable=True
    )

    roster_date = Column(
        Date,
        nullable=False
    )

    status = Column(
        Enum(RosterStatus),
        default=RosterStatus.WORK,
        nullable=False
    )

    notes = Column(
        String(500),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    employee = relationship("Employee")
    brand = relationship("Brand")
    process = relationship("Process")

    def __repr__(self):
        return (
            f"<RosterEntry("
            f"employee_id={self.employee_id}, "
            f"roster_date={self.roster_date}, "
            f"status={self.status})>"
        )
