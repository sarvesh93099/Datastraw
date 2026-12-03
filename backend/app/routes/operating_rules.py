
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.brand import Brand
from app.models.process import Process
from app.models.operating_rule import OperatingRule

router = APIRouter(
    prefix="/operating-rules",
    tags=["Operating Rules"]
)


class OperatingRuleCreate(BaseModel):
    brand_id: int
    process_id: int
    operates_on_sunday: bool = False
    operates_on_public_holidays: bool = False
    minimum_staffing: int = Field(default=1, ge=1)
    is_active: bool = True


class OperatingRuleUpdate(BaseModel):
    operates_on_sunday: bool | None = None
    operates_on_public_holidays: bool | None = None
    minimum_staffing: int | None = Field(default=None, ge=1)
    is_active: bool | None = None


@router.post("/")
def create_operating_rule(
    rule_data: OperatingRuleCreate,
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(Brand.id == rule_data.brand_id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    process = db.query(Process).filter(Process.id == rule_data.process_id).first()
    if not process:
        raise HTTPException(status_code=404, detail="Process not found")

    existing = db.query(OperatingRule).filter(
        OperatingRule.brand_id == rule_data.brand_id,
        OperatingRule.process_id == rule_data.process_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Operating rule already exists for this brand and process"
        )

    new_rule = OperatingRule(**rule_data.model_dump())
    db.add(new_rule)
    db.commit()
    db.refresh(new_rule)

    return new_rule


@router.get("/")
def get_operating_rules(db: Session = Depends(get_db)):
    return db.query(OperatingRule).all()


@router.put("/{rule_id}")
def update_operating_rule(
    rule_id: int,
    rule_data: OperatingRuleUpdate,
    db: Session = Depends(get_db)
):
    rule = db.query(OperatingRule).filter(
        OperatingRule.id == rule_id
    ).first()

    if not rule:
        raise HTTPException(status_code=404, detail="Operating rule not found")

    for key, value in rule_data.model_dump(exclude_unset=True).items():
        setattr(rule, key, value)

    db.commit()
    db.refresh(rule)

    return rule


@router.delete("/{rule_id}")
def delete_operating_rule(
    rule_id: int,
    db: Session = Depends(get_db)
):
    rule = db.query(OperatingRule).filter(
        OperatingRule.id == rule_id
    ).first()

    if not rule:
        raise HTTPException(status_code=404, detail="Operating rule not found")

    db.delete(rule)
    db.commit()

    return {"message": "Operating rule deleted successfully"}
