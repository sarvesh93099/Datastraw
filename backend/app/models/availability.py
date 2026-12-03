from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    Boolean,
    String,
    DateTime,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import relationship

from app.database import Base


class EmployeeAvailability(Base):
    __tablename__ = "employee_availability"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "day_of_week",
            name="unique_employee_weekday"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    # Monday = 0, Tuesday = 1 ... Sunday = 6
    day_of_week = Column(Integer, nullable=False)

    is_available = Column(Boolean, default=True, nullable=False)

    preferred = Column(Boolean, default=False, nullable=False)

    notes = Column(String(300), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    employee = relationship(
        "Employee",
        back_populates="availability_records"
    )

    def __repr__(self):
        return (
            f"<EmployeeAvailability(employee_id={self.employee_id}, "
            f"day_of_week={self.day_of_week})>"
        )