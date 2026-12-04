"""Small, fictional sample team for a fresh local database."""
from app.models.assignment import Assignment
from app.models.availability import EmployeeAvailability
from app.models.brand import Brand
from app.models.employee import Employee
from app.models.operating_rule import OperatingRule
from app.models.pod import Pod
from app.models.process import Process
from app.models.holiday import Holiday
from app.models.coverage import CoverageRequirement


def seed_demo_data(db):
    # Existing user records do not mean the assessment sample is present. Use
    # stable demo employee codes as an idempotency marker and preserve user data.
    if db.query(Employee).filter(Employee.employee_code.like("DS-%")).first():
        return
    process_specs = [("Customer Support", "CS"), ("Abandoned Cart", "ACC"), ("Retention", "RET"), ("Delivery Reports", "NDR")]
    processes = []
    for name, code in process_specs:
        item = db.query(Process).filter(Process.code == code).first()
        if not item:
            item = Process(name=name, code=code, description=f"{name} operations")
            db.add(item)
        processes.append(item)
    db.flush()
    pod_names = ["North", "South", "Central", "West"]
    pods = []
    for name in pod_names:
        pod = db.query(Pod).filter(Pod.name == name).first()
        if not pod:
            pod = Pod(name=name, description=f"{name} operations pod")
            db.add(pod)
        pods.append(pod)
    db.flush()
    brand_names = ["Aster & Oak", "Goodwell", "Morrow", "Fieldwork", "Sunday Supply", "Little Loom", "Kindred Home", "Pine & Press", "Brightland", "Common Thread", "Northstar", "Wilder", "Daybreak", "Olive Studio", "Paper & Pine", "Blue Hour", "Mellow Goods", "Everform", "Juniper Lane", "Softspace", "Harbor & Hill", "Cedar House", "Goldfinch", "Open Road", "Studio North"]
    brands = []
    for name in brand_names:
        brand = db.query(Brand).filter(Brand.name == name).first()
        if not brand:
            brand = Brand(name=name, description="Customer operations")
            db.add(brand)
        brands.append(brand)
    db.flush()
    names = ["Aarav Mehta", "Diya Shah", "Kabir Rao", "Anaya Nair", "Ishaan Das", "Meera Iyer", "Reyansh Kulkarni", "Sana Khan", "Vivaan Joshi", "Aditi Menon", "Arjun Patel", "Myra Bose", "Rohan Verma", "Kiara Sen", "Dev Malhotra", "Tara Reddy", "Neil Kapoor", "Ira Sinha", "Advik Jain", "Nisha Roy", "Samir Gupta", "Riya Thomas", "Kunal Bhat", "Zoya Ali", "Manav Pillai", "Avni Ghosh", "Yash Bansal", "Sara Dutta", "Dhruv Anand", "Leela Krishnan"]
    employees = []
    for i, name in enumerate(names):
        e = Employee(name=name, email=f"{name.lower().replace(' ', '.')}@example.com", employee_code=f"DS-{i+1:03}", pod_id=pods[i % len(pods)].id)
        employees.append(e)
        db.add(e)
    db.flush()
    for index, employee in enumerate(employees):
        brand_index = index if index < 20 else 20 + (index - 20) // 2
        brand = brands[brand_index]
        # One dedicated operator for 80% of brands; the rest share small teams.
        process = processes[index % 4] if index < 20 else processes[(index - 20) % 4]
        db.add(Assignment(employee_id=employee.id, brand_id=brand.id, process_id=process.id))
        # Solo brand owners support all listed processes for that client.
        if index < 20:
            for p in processes:
                if p.id != process.id:
                    db.add(Assignment(employee_id=employee.id, brand_id=brand.id, process_id=p.id))
        # One weekly rest day per employee, staggered across the week.
        weekly_off = 6 if index < 20 else index % 7
        db.add(EmployeeAvailability(employee_id=employee.id, day_of_week=weekly_off, is_available=False, preferred=False, notes="Recurring weekly off"))
        if index >= 20:
            # The small shared teams overlap on each process so a weekly off
            # does not leave a client without its minimum coverage.
            for shared_process in processes:
                if shared_process.id != process.id:
                    db.add(Assignment(employee_id=employee.id, brand_id=brand.id, process_id=shared_process.id))
        if index >= 20 and index in (22, 25, 28):
            # Pick the next shared-team brand, ensuring this assignment is
            # distinct from the employee's primary shared-team brand.
            secondary_brand_index = 21 + (brand_index - 20) % 4
            secondary_brand = brands[secondary_brand_index]
            db.add(Assignment(employee_id=employee.id, brand_id=secondary_brand.id, process_id=processes[0].id))
    # If the workspace already contains a client with a two-person coverage
    # requirement, use two demo employees as cross-brand backup instead of
    # lowering or deleting that existing requirement.
    for existing_brand in db.query(Brand).all():
        if existing_brand.name in brand_names:
            continue
        required_staff = db.query(OperatingRule).filter(OperatingRule.brand_id == existing_brand.id, OperatingRule.minimum_staffing >= 2).first()
        required_staff = required_staff or db.query(CoverageRequirement).filter(CoverageRequirement.brand_id == existing_brand.id, CoverageRequirement.minimum_employees >= 2).first()
        if required_staff:
            for employee in employees[:2]:
                existing_assignment = db.query(Assignment).filter(Assignment.employee_id == employee.id, Assignment.brand_id == existing_brand.id, Assignment.process_id == processes[0].id).first()
                if not existing_assignment:
                    db.add(Assignment(employee_id=employee.id, brand_id=existing_brand.id, process_id=processes[0].id))
    for i, brand in enumerate(brands):
        for p in processes:
            if not db.query(OperatingRule).filter(OperatingRule.brand_id == brand.id, OperatingRule.process_id == p.id).first():
                db.add(OperatingRule(brand_id=brand.id, process_id=p.id, operates_on_sunday=(i % 3 == 0 and i >= 20), operates_on_public_holidays=i % 5 == 0, minimum_staffing=1))
    db.flush()
    for pod, employee in zip(pods, employees[:4]):
        pod.lead_employee_id = employee.id
    # One dated holiday lets the demo show client-specific holiday coverage.
    if not db.query(Holiday).filter(Holiday.name == "Demo public holiday").first():
        from datetime import date, timedelta
        holiday_date = date.today() + timedelta(days=14)
        if not db.query(Holiday).filter(Holiday.holiday_date == holiday_date).first():
            db.add(Holiday(name="Demo public holiday", holiday_date=holiday_date, description="Fictional sample holiday for roster planning"))
    db.commit()
