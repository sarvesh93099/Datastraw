from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from sqlalchemy.orm import relationship

from app.database import Base


class Process(Base):
    __tablename__ = "processes"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), unique=True, nullable=False)

    code = Column(String(20), unique=True, nullable=False)

    description = Column(String(500), nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    assignments = relationship(
        "Assignment",
        back_populates="process"
    )

    def __repr__(self):
        return f"<Process(name='{self.name}', code='{self.code}')>"