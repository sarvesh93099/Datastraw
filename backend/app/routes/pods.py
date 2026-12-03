
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models.pod import Pod
from app.models.employee import Employee

router = APIRouter(
    prefix="/pods",
    tags=["Pods"]
)


# Request models
class PodCreate(BaseModel):
    name: str
    description: str | None = None
    lead_employee_id: int | None = None


class PodUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    lead_employee_id: int | None = None
    is_active: bool | None = None


# Create a pod
@router.post("/")
def create_pod(
    pod_data: PodCreate,
    db: Session = Depends(get_db)
):
    existing_pod = db.query(Pod).filter(
        Pod.name == pod_data.name
    ).first()

    if existing_pod:
        raise HTTPException(
            status_code=400,
            detail="Pod already exists"
        )

    if pod_data.lead_employee_id is not None:
        lead = db.query(Employee).filter(
            Employee.id == pod_data.lead_employee_id
        ).first()

        if not lead:
            raise HTTPException(
                status_code=404,
                detail="Pod lead employee not found"
            )

    new_pod = Pod(**pod_data.model_dump())

    db.add(new_pod)
    db.commit()
    db.refresh(new_pod)

    return new_pod


# View all pods
@router.get("/")
def get_pods(db: Session = Depends(get_db)):
    return db.query(Pod).all()


# View one pod
@router.get("/{pod_id}")
def get_pod(
    pod_id: int,
    db: Session = Depends(get_db)
):
    pod = db.query(Pod).filter(
        Pod.id == pod_id
    ).first()

    if not pod:
        raise HTTPException(
            status_code=404,
            detail="Pod not found"
        )

    return pod


# Update a pod
@router.put("/{pod_id}")
def update_pod(
    pod_id: int,
    pod_data: PodUpdate,
    db: Session = Depends(get_db)
):
    pod = db.query(Pod).filter(
        Pod.id == pod_id
    ).first()

    if not pod:
        raise HTTPException(
            status_code=404,
            detail="Pod not found"
        )

    update_data = pod_data.model_dump(exclude_unset=True)

    if "name" in update_data:
        duplicate = db.query(Pod).filter(
            Pod.name == update_data["name"],
            Pod.id != pod_id
        ).first()

        if duplicate:
            raise HTTPException(
                status_code=400,
                detail="Another pod already uses this name"
            )

    if update_data.get("lead_employee_id") is not None:
        lead = db.query(Employee).filter(
            Employee.id == update_data["lead_employee_id"]
        ).first()

        if not lead:
            raise HTTPException(
                status_code=404,
                detail="Pod lead employee not found"
            )

    for key, value in update_data.items():
        setattr(pod, key, value)

    db.commit()
    db.refresh(pod)

    return pod


# Delete a pod
@router.delete("/{pod_id}")
def delete_pod(
    pod_id: int,
    db: Session = Depends(get_db)
):
    pod = db.query(Pod).filter(
        Pod.id == pod_id
    ).first()

    if not pod:
        raise HTTPException(
            status_code=404,
            detail="Pod not found"
        )

    employees = db.query(Employee).filter(
        Employee.pod_id == pod_id
    ).first()

    if employees:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a pod that has employees assigned"
        )

    db.delete(pod)
    db.commit()

    return {
        "message": "Pod deleted successfully"
    }
