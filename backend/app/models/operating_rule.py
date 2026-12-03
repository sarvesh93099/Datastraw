from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import relationship

from app.database import Base


class OperatingRule(Base):
    __tablename__ = "operating_rules"

    __table_args__ = (
        UniqueConstraint(
            "brand_id",
            "process_id",
            name="unique_brand_process_rule"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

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

    operates_on_sunday = Column(
        Boolean,
        default=False,
        nullable=False
    )

    operates_on_public_holidays = Column(
        Boolean,
        default=False,
        nullable=False
    )

    minimum_staffing = Column(
        Integer,
        default=1,
        nullable=False
    )

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    brand = relationship("Brand")

    process = relationship("Process")

    def __repr__(self):
        return (
            f"<OperatingRule(brand_id={self.brand_id}, "
            f"process_id={self.process_id}, "
            f"minimum_staffing={self.minimum_staffing})>"
        )