
from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import relationship

from app.database import Base


class CoverageRequirement(Base):
    __tablename__ = "coverage_requirements"

    __table_args__ = (
        UniqueConstraint(
            "brand_id",
            "process_id",
            "day_of_week",
            name="unique_daily_coverage"
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        index=True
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

    # Monday = 0, Tuesday = 1 ... Sunday = 6
    day_of_week = Column(
        Integer,
        nullable=False
    )

    minimum_employees = Column(
        Integer,
        default=1,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    brand = relationship("Brand")

    process = relationship("Process")

    def __repr__(self):
        return (
            f"<CoverageRequirement("
            f"brand_id={self.brand_id}, "
            f"process_id={self.process_id}, "
            f"day_of_week={self.day_of_week}, "
            f"minimum_employees={self.minimum_employees})>"
        )
