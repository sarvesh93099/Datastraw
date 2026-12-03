
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.brand import Brand
from app.models.process import Process
from app.models.coverage import CoverageRequirement

router = APIRouter(
    prefix="/coverage",
    tags=["Coverage Requirements"]
)


class CoverageCreate(BaseModel):
    brand_id: int
    process_id: int
    day_of_week: int = Field(ge=0, le=6)
    minimum_employees: int = Field(ge=1)


class CoverageUpdate(BaseModel):
    minimum_employees: int | None = Field(default=None, ge=1)


@router.post("/")
def create_coverage(
    coverage_data: CoverageCreate,
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(
        Brand.id == coverage_data.brand_id
    ).first()

    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    process = db.query(Process).filter(
        Process.id == coverage_data.process_id
    ).first()

    if not process:
        raise HTTPException(status_code=404, detail="Process not found")

    existing = db.query(CoverageRequirement).filter(
        CoverageRequirement.brand_id == coverage_data.brand_id,
        CoverageRequirement.process_id == coverage_data.process_id,
        CoverageRequirement.day_of_week == coverage_data.day_of_week
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Coverage requirement already exists for this day"
        )

    new_coverage = CoverageRequirement(**coverage_data.model_dump())

    db.add(new_coverage)
    db.commit()
    db.refresh(new_coverage)

    return new_coverage


@router.get("/")
def get_all_coverage(db: Session = Depends(get_db)):
    return db.query(CoverageRequirement).all()


@router.get("/brand/{brand_id}")
def get_brand_coverage(brand_id: int, db: Session = Depends(get_db)):
    return db.query(CoverageRequirement).filter(
        CoverageRequirement.brand_id == brand_id
    ).all()


@router.put("/{coverage_id}")
def update_coverage(
    coverage_id: int,
    coverage_data: CoverageUpdate,
    db: Session = Depends(get_db)
):
    coverage = db.query(CoverageRequirement).filter(
        CoverageRequirement.id == coverage_id
    ).first()

    if not coverage:
        raise HTTPException(status_code=404, detail="Coverage requirement not found")

    for key, value in coverage_data.model_dump(exclude_unset=True).items():
        setattr(coverage, key, value)

    db.commit()
    db.refresh(coverage)

    return coverage


@router.delete("/{coverage_id}")
def delete_coverage(
    coverage_id: int,
    db: Session = Depends(get_db)
):
    coverage = db.query(CoverageRequirement).filter(
        CoverageRequirement.id == coverage_id
    ).first()

    if not coverage:
        raise HTTPException(status_code=404, detail="Coverage requirement not found")

    db.delete(coverage)
    db.commit()

    return {"message": "Coverage requirement deleted successfully"}
