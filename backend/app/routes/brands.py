
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models.brand import Brand
from app.models.assignment import Assignment

router = APIRouter(
    prefix="/brands",
    tags=["Brands"]
)


# Request models
class BrandCreate(BaseModel):
    name: str
    description: str | None = None


class BrandUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


# Add a brand
@router.post("/")
def create_brand(
    brand_data: BrandCreate,
    db: Session = Depends(get_db)
):
    existing_brand = db.query(Brand).filter(
        Brand.name == brand_data.name
    ).first()

    if existing_brand:
        raise HTTPException(
            status_code=400,
            detail="Brand already exists"
        )

    new_brand = Brand(**brand_data.model_dump())

    db.add(new_brand)
    db.commit()
    db.refresh(new_brand)

    return new_brand


# View all brands
@router.get("/")
def get_brands(db: Session = Depends(get_db)):
    return db.query(Brand).all()


# View one brand
@router.get("/{brand_id}")
def get_brand(
    brand_id: int,
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(
        Brand.id == brand_id
    ).first()

    if not brand:
        raise HTTPException(
            status_code=404,
            detail="Brand not found"
        )

    return brand


# Update a brand
@router.put("/{brand_id}")
def update_brand(
    brand_id: int,
    brand_data: BrandUpdate,
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(
        Brand.id == brand_id
    ).first()

    if not brand:
        raise HTTPException(
            status_code=404,
            detail="Brand not found"
        )

    update_data = brand_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(brand, key, value)

    db.commit()
    db.refresh(brand)

    return brand


# Delete a brand
@router.delete("/{brand_id}")
def delete_brand(
    brand_id: int,
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(
        Brand.id == brand_id
    ).first()

    if not brand:
        raise HTTPException(
            status_code=404,
            detail="Brand not found"
        )

    existing_assignment = db.query(Assignment).filter(
        Assignment.brand_id == brand_id
    ).first()

    if existing_assignment:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete brand because employees are assigned to it"
        )

    db.delete(brand)
    db.commit()

    return {"message": "Brand deleted successfully"}
