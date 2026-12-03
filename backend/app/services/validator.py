"""Explain required coverage gaps in a prepared monthly roster."""
from calendar import monthrange
from datetime import date

from app.models.assignment import Assignment
from app.models.coverage import CoverageRequirement
from app.models.employee import Employee
from app.models.holiday import Holiday
from app.models.leave import Leave, LeaveStatus
from app.models.operating_rule import OperatingRule
from app.models.roster import RosterEntry, RosterStatus


def validate_month(db, year: int, month: int):
    start, end = date(year, month, 1), date(year, month, monthrange(year, month)[1])
    entries = {(e.employee_id, e.roster_date): e.status for e in db.query(RosterEntry).filter(RosterEntry.roster_date >= start, RosterEntry.roster_date <= end).all()}
    assignments = db.query(Assignment).filter(Assignment.is_active.is_(True)).all()
    staff_by_pair = {}
    for a in assignments:
        staff_by_pair.setdefault((a.brand_id, a.process_id), set()).add(a.employee_id)
    rules = {(r.brand_id, r.process_id): r for r in db.query(OperatingRule).filter(OperatingRule.is_active.is_(True)).all()}
    coverage = {(c.brand_id, c.process_id, c.day_of_week): c.minimum_employees for c in db.query(CoverageRequirement).all()}
    holidays = {h.holiday_date for h in db.query(Holiday).filter(Holiday.is_active.is_(True), Holiday.holiday_date >= start, Holiday.holiday_date <= end).all()}
    approved = db.query(Leave).filter(Leave.status == LeaveStatus.APPROVED, Leave.end_date >= start, Leave.start_date <= end).all()
    active_ids = {e.id for e in db.query(Employee).filter(Employee.is_active.is_(True)).all()}
    gaps = []
    for day_number in range(1, end.day + 1):
        current = date(year, month, day_number)
        for pair, employee_ids in staff_by_pair.items():
            rule = rules.get(pair)
            min_staff = coverage.get((*pair, current.weekday()), rule.minimum_staffing if rule else 1)
            if current.weekday() == 6 and not (rule and rule.operates_on_sunday):
                continue
            if current in holidays and not (rule and rule.operates_on_public_holidays):
                continue
            on_leave = {x.employee_id for x in approved if x.start_date <= current <= x.end_date}
            # The daily status is authoritative here. This lets a manager explicitly
            # override a recurring weekly off and immediately see whether it closes a gap.
            working = [eid for eid in employee_ids & active_ids if entries.get((eid, current)) == RosterStatus.WORK and eid not in on_leave]
            if len(working) < min_staff:
                gaps.append({"date": current.isoformat(), "brand_id": pair[0], "process_id": pair[1], "required": min_staff, "available": len(working), "shortfall": min_staff-len(working), "assigned_employee_ids": sorted(employee_ids)})
    return gaps
