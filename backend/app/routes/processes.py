
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models.process import Process
from app.models.assignment import Assignment
from app.models.operating_rule import OperatingRule
from app.models.coverage import CoverageRequirement

router = APIRouter(
    prefix="/processes",
    tags=["Processes"]
)


# Request models
class ProcessCreate(BaseModel):
    name: str
    code: str
    description: str | None = None


class ProcessUpdate(BaseModel):
    name: str | None = None
    code: str | None = None
    description: str | None = None
    is_active: bool | None = None


# Add a process
@router.post("/")
def create_process(
    process_data: ProcessCreate,
    db: Session = Depends(get_db)
):
    existing_process = db.query(Process).filter(
        (Process.name == process_data.name) |
        (Process.code == process_data.code)
    ).first()

    if existing_process:
        raise HTTPException(
            status_code=400,
            detail="Process name or code already exists"
        )

    new_process = Process(**process_data.model_dump())

    db.add(new_process)
    db.commit()
    db.refresh(new_process)

    return new_process


# View all processes
@router.get("/")
def get_processes(db: Session = Depends(get_db)):
    return db.query(Process).all()


# View one process
@router.get("/{process_id}")
def get_process(
    process_id: int,
    db: Session = Depends(get_db)
):
    process = db.query(Process).filter(
        Process.id == process_id
    ).first()

    if not process:
        raise HTTPException(
            status_code=404,
            detail="Process not found"
        )

    return process


# Update a process
@router.put("/{process_id}")
def update_process(
    process_id: int,
    process_data: ProcessUpdate,
    db: Session = Depends(get_db)
):
    process = db.query(Process).filter(
        Process.id == process_id
    ).first()

    if not process:
        raise HTTPException(
            status_code=404,
            detail="Process not found"
        )

    update_data = process_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(process, key, value)

    db.commit()
    db.refresh(process)

    return process


# Delete a process
@router.delete("/{process_id}")
def delete_process(
    process_id: int,
    db: Session = Depends(get_db)
):
    process = db.query(Process).filter(
        Process.id == process_id
    ).first()

    if not process:
        raise HTTPException(
            status_code=404,
            detail="Process not found"
        )

    has_assignments = db.query(Assignment).filter(
        Assignment.process_id == process_id
    ).first()

    has_rules = db.query(OperatingRule).filter(
        OperatingRule.process_id == process_id
    ).first()

    has_coverage = db.query(CoverageRequirement).filter(
        CoverageRequirement.process_id == process_id
    ).first()

    if has_assignments or has_rules or has_coverage:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a process that is being used"
        )

    db.delete(process)
    db.commit()

    return {"message": "Process deleted successfully"}
