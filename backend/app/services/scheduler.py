"""Deterministic monthly roster preparation."""
from calendar import monthrange
from datetime import date

from sqlalchemy.orm import Session

from app.models.assignment import Assignment
from app.models.availability import EmployeeAvailability
from app.models.employee import Employee
from app.models.holiday import Holiday
from app.models.leave import Leave, LeaveStatus
from app.models.operating_rule import OperatingRule
from app.models.roster import RosterEntry, RosterStatus


def generate_month(db: Session, year: int, month: int):
    """Create one daily status per active employee; retain assignments as responsibilities."""
    if month < 1 or month > 12:
        raise ValueError("Month must be between 1 and 12")
    start, end = date(year, month, 1), date(year, month, monthrange(year, month)[1])
    existing = {
        (entry.employee_id, entry.roster_date): entry
        for entry in db.query(RosterEntry).filter(RosterEntry.roster_date >= start, RosterEntry.roster_date <= end).all()
    }
    employees = db.query(Employee).filter(Employee.is_active.is_(True)).all()
    assignments = {}
    for assignment in db.query(Assignment).filter(Assignment.is_active.is_(True)).order_by(Assignment.id).all():
        assignments.setdefault(assignment.employee_id, []).append(assignment)
    unavailable = {(a.employee_id, a.day_of_week) for a in db.query(EmployeeAvailability).filter(EmployeeAvailability.is_available.is_(False)).all()}
    holidays = {h.holiday_date: h.name for h in db.query(Holiday).filter(Holiday.is_active.is_(True), Holiday.holiday_date >= start, Holiday.holiday_date <= end).all()}
    approved = db.query(Leave).filter(Leave.status == LeaveStatus.APPROVED, Leave.end_date >= start, Leave.start_date <= end).all()
    rules = {(r.brand_id, r.process_id): r for r in db.query(OperatingRule).filter(OperatingRule.is_active.is_(True)).all()}
    entries = []
    for day_number in range(1, end.day + 1):
        current = date(year, month, day_number)
        for employee in employees:
            leave = next((x for x in approved if x.employee_id == employee.id and x.start_date <= current <= x.end_date), None)
            employee_assignments = assignments.get(employee.id, [])
            holiday_coverage = any((rule := rules.get((assignment.brand_id, assignment.process_id))) and rule.operates_on_public_holidays for assignment in employee_assignments)
            if leave:
                status, note = RosterStatus.LEAVE, f"Approved {leave.leave_type.value.lower()} leave"
            elif current in holidays and not holiday_coverage:
                status, note = RosterStatus.HOLIDAY, holidays[current]
            elif (employee.id, current.weekday()) in unavailable:
                status, note = RosterStatus.OFF, "Weekly off"
            else:
                status, note = RosterStatus.WORK, None
            entry = existing.get((employee.id, current))
            if entry and entry.notes == "Manually updated":
                continue
            if entry:
                entry.status, entry.notes = status, note
            else:
                primary_assignment = employee_assignments[0] if employee_assignments else None
                entries.append(RosterEntry(
                    employee_id=employee.id,
                    brand_id=primary_assignment.brand_id if primary_assignment else None,
                    process_id=primary_assignment.process_id if primary_assignment else None,
                    roster_date=current,
                    status=status,
                    notes=note,
                ))
    db.add_all(entries)
    db.commit()
    return len(entries)
