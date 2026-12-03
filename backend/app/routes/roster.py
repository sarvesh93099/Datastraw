from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.assignment import Assignment
from app.models.brand import Brand
from app.models.employee import Employee
from app.models.pod import Pod
from app.models.process import Process
from app.models.roster import RosterEntry, RosterStatus
from app.services.scheduler import generate_month
from app.services.validator import validate_month

router = APIRouter(prefix="/roster", tags=["Roster"])


class GenerateRequest(BaseModel):
    year: int = Field(ge=2020, le=2100)
    month: int = Field(ge=1, le=12)


class EntryUpdate(BaseModel):
    status: RosterStatus


@router.post("/generate")
def prepare_roster(payload: GenerateRequest, db: Session = Depends(get_db)):
    count = generate_month(db, payload.year, payload.month)
    return {"entries_created": count, "year": payload.year, "month": payload.month, "gaps": validate_month(db, payload.year, payload.month)}


@router.get("/month")
def get_month(year: int = Query(ge=2020, le=2100), month: int = Query(ge=1, le=12), db: Session = Depends(get_db)):
    from calendar import monthrange
    start, end = date(year, month, 1), date(year, month, monthrange(year, month)[1])
    entries = db.query(RosterEntry).filter(RosterEntry.roster_date >= start, RosterEntry.roster_date <= end).order_by(RosterEntry.roster_date, RosterEntry.employee_id).all()
    employees = {e.id: e for e in db.query(Employee).all()}
    pods = {p.id: p for p in db.query(Pod).all()}
    return [{"id": x.id, "employee_id": x.employee_id, "employee_name": employees[x.employee_id].name, "pod_id": employees[x.employee_id].pod_id, "pod_name": pods.get(employees[x.employee_id].pod_id).name if pods.get(employees[x.employee_id].pod_id) else "Unassigned", "date": x.roster_date.isoformat(), "status": x.status.value, "notes": x.notes} for x in entries if x.employee_id in employees]


@router.get("/summary")
def get_summary(year: int = Query(ge=2020, le=2100), month: int = Query(ge=1, le=12), db: Session = Depends(get_db)):
    from calendar import monthrange
    start, end = date(year, month, 1), date(year, month, monthrange(year, month)[1])
    prepared = db.query(RosterEntry.id).filter(RosterEntry.roster_date >= start, RosterEntry.roster_date <= end).first()
    return {"gaps": validate_month(db, year, month) if prepared else []}


@router.get("/directory")
def get_directory(db: Session = Depends(get_db)):
    employees = db.query(Employee).filter(Employee.is_active.is_(True)).order_by(Employee.name).all()
    pods = {p.id: p.name for p in db.query(Pod).all()}
    brands = {b.id: b.name for b in db.query(Brand).all()}
    processes = {p.id: p.name for p in db.query(Process).all()}
    assignments = db.query(Assignment).filter(Assignment.is_active.is_(True)).all()
    by_employee = {}
    for a in assignments:
        by_employee.setdefault(a.employee_id, []).append({"brand": brands.get(a.brand_id), "process": processes.get(a.process_id)})
    return [{"id": e.id, "name": e.name, "code": e.employee_code, "email": e.email, "pod": pods.get(e.pod_id, "Unassigned"), "assignments": by_employee.get(e.id, [])} for e in employees]


@router.put("/entries/{entry_id}")
def update_entry(entry_id: int, payload: EntryUpdate, db: Session = Depends(get_db)):
    entry = db.query(RosterEntry).filter(RosterEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Roster entry not found")
    entry.status = payload.status
    entry.notes = "Manually updated"
    db.commit()
    db.refresh(entry)
    return {"id": entry.id, "status": entry.status.value, "notes": entry.notes}
