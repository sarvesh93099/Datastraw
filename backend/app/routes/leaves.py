
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models.employee import Employee
from app.models.leave import Leave, LeaveType, LeaveStatus

router = APIRouter(
    prefix="/leaves",
    tags=["Leave Management"]
)


# Request models
class LeaveCreate(BaseModel):
    employee_id: int
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: str | None = None


class LeaveStatusUpdate(BaseModel):
    status: LeaveStatus


# Apply for leave
@router.post("/")
def create_leave(
    leave_data: LeaveCreate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == leave_data.employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=400,
            detail="Inactive employees cannot apply for leave"
        )

    if leave_data.start_date > leave_data.end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date"
        )

    new_leave = Leave(
        **leave_data.model_dump()
    )

    db.add(new_leave)
    db.commit()
    db.refresh(new_leave)

    return new_leave


# View all leave requests
@router.get("/")
def get_all_leaves(db: Session = Depends(get_db)):
    return db.query(Leave).all()


# View leave requests for one employee
@router.get("/employee/{employee_id}")
def get_employee_leaves(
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

    return db.query(Leave).filter(
        Leave.employee_id == employee_id
    ).all()


# Approve or reject leave
@router.put("/{leave_id}/status")
def update_leave_status(
    leave_id: int,
    status_data: LeaveStatusUpdate,
    db: Session = Depends(get_db)
):
    leave = db.query(Leave).filter(
        Leave.id == leave_id
    ).first()

    if not leave:
        raise HTTPException(
            status_code=404,
            detail="Leave request not found"
        )

    leave.status = status_data.status

    db.commit()
    db.refresh(leave)

    return leave
