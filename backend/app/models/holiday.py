
from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    Boolean,
    DateTime,
    func
)

from app.database import Base


class Holiday(Base):
    __tablename__ = "holidays"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(150),
        nullable=False
    )

    holiday_date = Column(
        Date,
        unique=True,
        nullable=False
    )

    description = Column(
        String(500),
        nullable=True
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    def __repr__(self):
        return (
            f"<Holiday("
            f"name='{self.name}', "
            f"holiday_date={self.holiday_date})>"
        )
