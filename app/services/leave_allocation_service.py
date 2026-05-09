from sqlalchemy.orm import Session
from app.db.models.leave_allocation import LeaveAllocation
from app.db.models.employee import Employee
from app.core.exceptions import AppException
from app.db.models.leave_type import LeaveType
from sqlalchemy import func
from datetime import date
import math


# =========================
# CREATE
# =========================
def create_leave_allocation(db: Session, payload):
    obj = LeaveAllocation(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# =========================
# GET BY EMPLOYEE ID
# =========================
def get_by_employee_id(db: Session, employee_id: int, year: int):
    records = db.query(LeaveAllocation).filter(
        LeaveAllocation.employee_id == employee_id,
        LeaveAllocation.year == year
    ).all()

    if not records:
        raise AppException("No leave allocation found")

    emp = db.query(Employee).filter(Employee.id == employee_id).first()

    result = []

    for obj in records:
        data = {
            column.name: getattr(obj, column.name)
            for column in obj.__table__.columns
        }

        leave_type = db.query(LeaveType).filter(
            LeaveType.id == obj.leave_type_id
        ).first()

        data.update({
            "employee_code": emp.employee_code if emp else None,
            "first_name": emp.first_name if emp else None,
            "last_name": emp.last_name if emp else None,

            "leave_type_name": leave_type.name if leave_type else None,
            "leave_type_code": leave_type.code if leave_type else None
        })

        result.append(data)

    # 🔥 SUMMARY (Aggregate)
    summary = db.query(
        func.coalesce(func.sum(LeaveAllocation.allocated_leaves), 0),
        func.coalesce(func.sum(LeaveAllocation.used_leaves), 0),
        func.coalesce(func.sum(LeaveAllocation.applied_leaves), 0)
    ).filter(
        LeaveAllocation.employee_id == employee_id,
        LeaveAllocation.year == year
    ).first()

    return {
        "records": result,
        "summary": {
            "total_allocated": float(summary[0]),
            "total_used": float(summary[1]),
            "total_applied": float(summary[2]),
            "total_available": float(summary[0] - summary[1] - summary[2])
        }
    }


# =========================
# GET BY ID
# =========================
def get_by_id(db: Session, id: int):
    obj = db.query(LeaveAllocation).filter(LeaveAllocation.id == id).first()

    if not obj:
        raise AppException("Leave allocation not found")

    emp = db.query(Employee).filter(Employee.id == obj.employee_id).first()

    leave_type = db.query(LeaveType).filter(
        LeaveType.id == obj.leave_type_id
    ).first()

    data = {
        column.name: getattr(obj, column.name)
        for column in obj.__table__.columns
    }

    data.update({
        "employee_code": emp.employee_code if emp else None,
        "first_name": emp.first_name if emp else None,
        "last_name": emp.last_name if emp else None,

        "leave_type_name": leave_type.name if leave_type else None,
        "leave_type_code": leave_type.code if leave_type else None
    })

    return data


# =========================
# UPDATE
# =========================
def update_leave_allocation(db: Session, id: int, payload):
    obj = db.query(LeaveAllocation).filter(LeaveAllocation.id == id).first()

    if not obj:
        raise AppException("Leave allocation not found")

    for k, v in payload.dict(exclude_unset=True).items():
        setattr(obj, k, v)

    db.commit()
    db.refresh(obj)

    return obj


def calculate_prorated_leaves(joining_date: date, max_per_year: float, year: int) -> int:
    """
    Prorate leaves and ALWAYS FLOOR (no decimals)
    Example: 6.67 → 6
    """

    if not joining_date:
        return 0

    # If employee joins in future year → no allocation
    if joining_date.year > year:
        return 0

    # If joined this year → prorate
    if joining_date.year == year:
        start_month = joining_date.month
    else:
        start_month = 1

    months_remaining = 12 - start_month + 1

    prorated = (max_per_year / 12) * months_remaining

    return math.floor(prorated)


def allocate_leaves_for_employee(db: Session, employee_id: int, year: int, user_id: int):
    emp = db.query(Employee).filter(
        Employee.id == employee_id,
        Employee.is_active == True,
        Employee.employment_status == "ACTIVE"
    ).first()

    if not emp:
        raise AppException("Active employee not found")

    leave_types = db.query(LeaveType).filter(LeaveType.is_active.is_(True)).all()

    if not leave_types:
        raise AppException("No active leave types found")

    created = []

    for lt in leave_types:

        existing = db.query(LeaveAllocation).filter(
            LeaveAllocation.employee_id == emp.id,
            LeaveAllocation.leave_type_id == lt.id,
            LeaveAllocation.year == year
        ).first()

        if existing:
            continue

        allocated = calculate_prorated_leaves(
            emp.date_of_joining,
            float(lt.max_per_year or 0),
            year
        )

        obj = LeaveAllocation(
            employee_id=emp.id,
            leave_type_id=lt.id,
            year=year,
            allocated_leaves=allocated,
            carry_forward_leaves=0,
            used_leaves=0,
            applied_leaves=0,
            created_by=user_id,
            updated_by=user_id
        )

        db.add(obj)
        created.append(obj)

    db.commit()

    return {
        "employee_id": emp.id,
        "allocations_created": len(created)
    }


def allocate_leaves_for_all_employees(db: Session, year: int, user_id: int):
    employees = db.query(Employee).filter(
        Employee.is_active == True,
        Employee.employment_status == "ACTIVE"
    ).all()

    if not employees:
        raise AppException("No active employees found")

    leave_types = db.query(LeaveType).filter(LeaveType.is_active.is_(True)).all()

    if not leave_types:
        raise AppException("No active leave types found")

    total_created = 0

    for emp in employees:
        for lt in leave_types:

            existing = db.query(LeaveAllocation).filter(
                LeaveAllocation.employee_id == emp.id,
                LeaveAllocation.leave_type_id == lt.id,
                LeaveAllocation.year == year
            ).first()

            if existing:
                continue

            allocated = calculate_prorated_leaves(
                emp.date_of_joining,
                float(lt.max_per_year or 0),
                year
            )

            obj = LeaveAllocation(
                employee_id=emp.id,
                leave_type_id=lt.id,
                year=year,
                allocated_leaves=allocated,
                carry_forward_leaves=0,
                used_leaves=0,
                applied_leaves=0,
                created_by=user_id,
                updated_by=user_id
            )

            db.add(obj)
            total_created += 1

    db.commit()

    return {
        "employees_processed": len(employees),
        "allocations_created": total_created
    }