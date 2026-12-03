
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    func
)

from sqlalchemy.orm import relationship

from app.database import Base


class Pod(Base):
    __tablename__ = "pods"

    # Unique ID for every pod
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # Pod name
    name = Column(
        String(100),
        unique=True,
        nullable=False
    )

    # Additional pod information
    description = Column(
        String(500),
        nullable=True
    )

    # Employee who leads this pod
    lead_employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=True
    )

    # Pod active status
    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    # Creation timestamp
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # All employees belonging to this pod
    employees = relationship(
        "Employee",
        back_populates="pod",
        foreign_keys="Employee.pod_id"
    )

    # Employee responsible for leading this pod
    lead_employee = relationship(
        "Employee",
        foreign_keys=[lead_employee_id]
    )

    def __repr__(self):
        return f"<Pod(name='{self.name}')>"
