
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import date

from app.database import get_db
from app.models.holiday import Holiday

router = APIRouter(
    prefix="/holidays",
    tags=["Holiday Management"]
)


class HolidayCreate(BaseModel):
    name: str
    holiday_date: date
    description: str | None = None


class HolidayUpdate(BaseModel):
    name: str | None = None
    holiday_date: date | None = None
    description: str | None = None
    is_active: bool | None = None


@router.post("/")
def create_holiday(
    holiday_data: HolidayCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(Holiday).filter(
        Holiday.holiday_date == holiday_data.holiday_date
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="A holiday already exists on this date"
        )

    new_holiday = Holiday(**holiday_data.model_dump())
    db.add(new_holiday)
    db.commit()
    db.refresh(new_holiday)

    return new_holiday


@router.get("/")
def get_holidays(db: Session = Depends(get_db)):
    return db.query(Holiday).order_by(Holiday.holiday_date).all()


@router.put("/{holiday_id}")
def update_holiday(
    holiday_id: int,
    holiday_data: HolidayUpdate,
    db: Session = Depends(get_db)
):
    holiday = db.query(Holiday).filter(
        Holiday.id == holiday_id
    ).first()

    if not holiday:
        raise HTTPException(status_code=404, detail="Holiday not found")

    updates = holiday_data.model_dump(exclude_unset=True)

    if "holiday_date" in updates:
        duplicate = db.query(Holiday).filter(
            Holiday.holiday_date == updates["holiday_date"],
            Holiday.id != holiday_id
        ).first()

        if duplicate:
            raise HTTPException(
                status_code=400,
                detail="Another holiday already exists on this date"
            )

    for key, value in updates.items():
        setattr(holiday, key, value)

    db.commit()
    db.refresh(holiday)

    return holiday


@router.delete("/{holiday_id}")
def delete_holiday(
    holiday_id: int,
    db: Session = Depends(get_db)
):
    holiday = db.query(Holiday).filter(
        Holiday.id == holiday_id
    ).first()

    if not holiday:
        raise HTTPException(status_code=404, detail="Holiday not found")

    db.delete(holiday)
    db.commit()

    return {"message": "Holiday deleted successfully"}
