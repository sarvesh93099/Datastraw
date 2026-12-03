from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    Boolean,
    DateTime,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Assignment(Base):
    __tablename__ = "assignments"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "brand_id",
            "process_id",
            name="unique_employee_brand_process"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    brand_id = Column(
        Integer,
        ForeignKey("brands.id"),
        nullable=False
    )

    process_id = Column(
        Integer,
        ForeignKey("processes.id"),
        nullable=False
    )

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    employee = relationship(
        "Employee",
        back_populates="assignments"
    )

    brand = relationship(
        "Brand",
        back_populates="assignments"
    )

    process = relationship(
        "Process",
        back_populates="assignments"
    )

    def __repr__(self):
        return (
            f"<Assignment(employee_id={self.employee_id}, "
            f"brand_id={self.brand_id}, process_id={self.process_id})>"
        )