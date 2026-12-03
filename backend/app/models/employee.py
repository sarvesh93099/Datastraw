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


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    employee_code = Column(String(50), unique=True, nullable=False)

    pod_id = Column(Integer, ForeignKey("pods.id"), nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    pod = relationship(
        "Pod",
        back_populates="employees",
        foreign_keys=[pod_id]
    )

    assignments = relationship("Assignment", back_populates="employee")
    leaves = relationship("Leave", back_populates="employee")

    availability_records = relationship(
        "EmployeeAvailability",
        back_populates="employee"
    )

    def __repr__(self):
        return f"<Employee(name='{self.name}', email='{self.email}')>"