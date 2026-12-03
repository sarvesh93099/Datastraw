
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models.assignment import Assignment
from app.models.employee import Employee
from app.models.brand import Brand
from app.models.process import Process

router = APIRouter(
    prefix="/assignments",
    tags=["Assignments"]
)


class AssignmentCreate(BaseModel):
    employee_id: int
    brand_id: int
    process_id: int


# Create an assignment
@router.post("/")
def create_assignment(
    assignment_data: AssignmentCreate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == assignment_data.employee_id,
        Employee.is_active == True
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Active employee not found"
        )

    brand = db.query(Brand).filter(
        Brand.id == assignment_data.brand_id,
        Brand.is_active == True
    ).first()

    if not brand:
        raise HTTPException(
            status_code=404,
            detail="Active brand not found"
        )

    process = db.query(Process).filter(
        Process.id == assignment_data.process_id,
        Process.is_active == True
    ).first()

    if not process:
        raise HTTPException(
            status_code=404,
            detail="Active process not found"
        )

    existing = db.query(Assignment).filter(
        Assignment.employee_id == assignment_data.employee_id,
        Assignment.brand_id == assignment_data.brand_id,
        Assignment.process_id == assignment_data.process_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="This assignment already exists"
        )

    new_assignment = Assignment(
        **assignment_data.model_dump()
    )

    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)

    return new_assignment


# View all assignments
@router.get("/")
def get_assignments(db: Session = Depends(get_db)):
    return db.query(Assignment).all()


# View assignments for one employee
@router.get("/employee/{employee_id}")
def get_employee_assignments(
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

    return db.query(Assignment).filter(
        Assignment.employee_id == employee_id
    ).all()


# Delete an assignment
@router.delete("/{assignment_id}")
def delete_assignment(
    assignment_id: int,
    db: Session = Depends(get_db)
):
    assignment = db.query(Assignment).filter(
        Assignment.id == assignment_id
    ).first()

    if not assignment:
        raise HTTPException(
            status_code=404,
            detail="Assignment not found"
        )

    db.delete(assignment)
    db.commit()

    return {
        "message": "Assignment deleted successfully"
    }
