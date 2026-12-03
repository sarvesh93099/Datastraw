
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models.employee import Employee

router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)


# Request model
class EmployeeCreate(BaseModel):
    name: str
    email: str
    employee_code: str
    pod_id: int | None = None


class EmployeeUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    employee_code: str | None = None
    pod_id: int | None = None
    is_active: bool | None = None


# Add employee
@router.post("/")
def create_employee(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db)
):
    existing_employee = db.query(Employee).filter(
        (Employee.email == employee_data.email) |
        (Employee.employee_code == employee_data.employee_code)
    ).first()

    if existing_employee:
        raise HTTPException(
            status_code=400,
            detail="Employee email or employee code already exists"
        )

    new_employee = Employee(**employee_data.model_dump())

    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    return new_employee


# Get all employees
@router.get("/")
def get_employees(db: Session = Depends(get_db)):
    return db.query(Employee).all()


# Get one employee
@router.get("/{employee_id}")
def get_employee(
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

    return employee


# Update employee
@router.put("/{employee_id}")
def update_employee(
    employee_id: int,
    employee_data: EmployeeUpdate,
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

    update_data = employee_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(employee, key, value)

    db.commit()
    db.refresh(employee)

    return employee


# Delete employee
@router.delete("/{employee_id}")
def delete_employee(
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

    db.delete(employee)
    db.commit()

    return {
        "message": "Employee deleted successfully"
    }
