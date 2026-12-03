
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.employee import Employee
from app.models.availability import EmployeeAvailability

router = APIRouter(
    prefix="/availability",
    tags=["Employee Availability"]
)


# Request model
class AvailabilityCreate(BaseModel):
    employee_id: int
    day_of_week: int = Field(ge=0, le=6)
    is_available: bool = True
    preferred: bool = False
    notes: str | None = None


class AvailabilityUpdate(BaseModel):
    is_available: bool | None = None
    preferred: bool | None = None
    notes: str | None = None


# Create or set employee availability
@router.post("/")
def create_availability(
    availability_data: AvailabilityCreate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == availability_data.employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    existing = db.query(EmployeeAvailability).filter(
        EmployeeAvailability.employee_id == availability_data.employee_id,
        EmployeeAvailability.day_of_week == availability_data.day_of_week
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Availability for this weekday already exists. Use PUT to update it."
        )

    new_availability = EmployeeAvailability(
        **availability_data.model_dump()
    )

    db.add(new_availability)
    db.commit()
    db.refresh(new_availability)

    return new_availability


# View all availability records
@router.get("/")
def get_all_availability(db: Session = Depends(get_db)):
    return db.query(EmployeeAvailability).all()


# View availability for one employee
@router.get("/employee/{employee_id}")
def get_employee_availability(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return db.query(EmployeeAvailability).filter(
        EmployeeAvailability.employee_id == employee_id
    ).order_by(EmployeeAvailability.day_of_week).all()


# Update availability
@router.put("/{availability_id}")
def update_availability(
    availability_id: int,
    availability_data: AvailabilityUpdate,
    db: Session = Depends(get_db)
):
    availability = db.query(EmployeeAvailability).filter(
        EmployeeAvailability.id == availability_id
    ).first()

    if not availability:
        raise HTTPException(
            status_code=404,
            detail="Availability record not found"
        )

    update_data = availability_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(availability, key, value)

    db.commit()
    db.refresh(availability)

    return availability


# Delete availability record
@router.delete("/{availability_id}")
def delete_availability(
    availability_id: int,
    db: Session = Depends(get_db)
):
    availability = db.query(EmployeeAvailability).filter(
        EmployeeAvailability.id == availability_id
    ).first()

    if not availability:
        raise HTTPException(
            status_code=404,
            detail="Availability record not found"
        )

    db.delete(availability)
    db.commit()

    return {
        "message": "Availability deleted successfully"
    }
