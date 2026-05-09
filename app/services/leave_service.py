from datetime import timedelta
from sqlalchemy.orm import Session, aliased

from app.db.models.leave import Leave
from app.db.models.leave_allocation import LeaveAllocation
from app.db.models.weekend_config import WeekendConfig
from app.db.models.holiday_calendar import HolidayCalendar
from app.db.models.leave_type import LeaveType
from app.db.models.employee import Employee
from decimal import Decimal

from app.core.exceptions import AppException
from datetime import datetime, timezone
from app.db.models.user import User
from app.services.leave_email_service import send_apply_email, send_approve_email, send_reject_email

# =========================
# WORKING DAYS CALCULATION
# =========================
def calculate_working_days(db, start_date, end_date, year):
    days = 0
    current = start_date

    while current <= end_date:
        weekday = current.weekday()  # 0=Mon

        is_weekend = db.query(WeekendConfig).filter(
            WeekendConfig.year == year,
            WeekendConfig.day_of_week == (weekday + 1) % 7,
            WeekendConfig.is_active == True
        ).first()

        is_holiday = db.query(HolidayCalendar).filter(
            HolidayCalendar.holiday_date == current,
            HolidayCalendar.is_active == True
        ).first()

        if not is_weekend and not is_holiday:
            days += 1

        current += timedelta(days=1)

    return days


# =========================
# APPLY LEAVE
# =========================
def apply_leave(db: Session, payload):

    year = payload.start_date.year

    # =========================
    # FETCH EMPLOYEE (NEW)
    # =========================
    employee = db.query(Employee).filter(
        Employee.id == payload.employee_id,
        Employee.is_active == True
    ).first()

    if not employee:
        raise AppException("Employee not found")

    reporting_employee_id = employee.manager_id

    # =========================
    # HALF DAY VALIDATION
    # =========================
    if payload.is_half_day:
        if payload.start_date != payload.end_date:
            raise AppException("Half day leave must be for single day")

        if payload.half_day_type not in ["FIRST_HALF", "SECOND_HALF"]:
            raise AppException("Invalid half day type")

        no_of_days = Decimal("0.5")

    else:
        days = calculate_working_days(
            db, payload.start_date, payload.end_date, year
        )
        no_of_days = Decimal(str(days))

    if no_of_days <= 0:
        raise AppException("Invalid leave duration")

    # =========================
    # OVERLAP CHECK
    # =========================
    existing_leaves = db.query(Leave).filter(
        Leave.employee_id == payload.employee_id,
        Leave.status.in_(["PENDING", "APPROVED"]),
        Leave.start_date <= payload.end_date,
        Leave.end_date >= payload.start_date
    ).all()

    for existing in existing_leaves:

        # FULL DAY conflict
        if not payload.is_half_day or not existing.is_half_day:
            raise AppException(
                f"Leave already exists between {existing.start_date} and {existing.end_date}"
            )

        # HALF DAY conflict (same slot)
        if (
            payload.start_date == existing.start_date
            and payload.half_day_type == existing.half_day_type
        ):
            raise AppException(
                f"{payload.half_day_type} already applied for this date"
            )

    # =========================
    # FETCH ALLOCATION
    # =========================
    allocation = db.query(LeaveAllocation).filter(
        LeaveAllocation.employee_id == payload.employee_id,
        LeaveAllocation.leave_type_id == payload.leave_type_id,
        LeaveAllocation.year == year
    ).first()

    if not allocation:
        raise AppException("Leave allocation not found")

    # =========================
    # BALANCE CHECK
    # =========================
    available = (
        allocation.allocated_leaves
        - allocation.used_leaves
        - allocation.applied_leaves
    )

    if no_of_days > available:
        raise AppException(f"Insufficient leave balance. Available: {available}")

    # =========================
    # CC HANDLING
    # =========================
    cc_str = ",".join(payload.cc_emails) if payload.cc_emails else None
    cc_list = payload.cc_emails if payload.cc_emails else []

    # =========================
    # CREATE LEAVE
    # =========================
    leave = Leave(
        employee_id=payload.employee_id,
        reporting_employee_id=reporting_employee_id,
        start_date=payload.start_date,
        end_date=payload.end_date,
        leave_type_id=payload.leave_type_id,
        no_of_days=no_of_days,
        is_half_day=payload.is_half_day,
        half_day_type=payload.half_day_type,
        comments=payload.comments,
        status="PENDING",
        cc_emails=cc_str
    )

    db.add(leave)

    # =========================
    # UPDATE ALLOCATION
    # =========================
    allocation.applied_leaves += no_of_days

    db.commit()
    db.refresh(leave)

    return leave

# =========================
# APPROVE
# =========================
def approve_leave(db: Session, leave_id: int, approver_id: int):

    # =========================
    # VALIDATE APPROVER
    # =========================
    if not approver_id:
        raise AppException("Approver ID is required")

    approver = db.query(User).filter(User.employee_id == approver_id).first()
    if not approver:
        raise AppException("Invalid approver")

    # =========================
    # FETCH LEAVE
    # =========================
    leave = db.query(Leave).filter(Leave.id == leave_id).first()

    if not leave:
        raise AppException("Leave not found")

    if leave.status == "APPROVED":
        raise AppException("Leave already approved")

    if leave.status == "REJECTED":
        raise AppException("Cannot approve rejected leave")

    if leave.status != "PENDING":
        raise AppException("Invalid leave status")

    # =========================
    # FETCH ALLOCATION
    # =========================
    allocation = db.query(LeaveAllocation).filter(
        LeaveAllocation.employee_id == leave.employee_id,
        LeaveAllocation.leave_type_id == leave.leave_type_id,
        LeaveAllocation.year == leave.start_date.year
    ).first()

    if not allocation:
        raise AppException("Leave allocation not found")

    # =========================
    # DECIMAL SAFE
    # =========================
    leave_days = Decimal(str(leave.no_of_days))

    if allocation.applied_leaves < leave_days:
        raise AppException("Invalid allocation state")

    # =========================
    # UPDATE ALLOCATION
    # =========================
    allocation.applied_leaves -= leave_days
    allocation.used_leaves += leave_days

    allocation.applied_leaves = max(allocation.applied_leaves, Decimal("0"))

    # =========================
    # UPDATE LEAVE
    # =========================
    leave.status = "APPROVED"
    leave.approved_by = approver_id
    leave.approved_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(leave)

    # =========================
    # EMAIL
    # =========================
    user = db.query(User).filter(User.employee_id == leave.employee_id).first()

    if user and user.email:
        cc_list = leave.cc_emails.split(",") if leave.cc_emails else []
        send_approve_email(user.email, leave, cc_list)

    return {"message": "Leave approved successfully"}

# =========================
# REJECT
# =========================
def reject_leave(db: Session, leave_id: int, rejected_by: int, reason: str):

    # =========================
    # VALIDATION
    # =========================
    if not rejected_by:
        raise AppException("Rejected by is required")

    if not reason or not reason.strip():
        raise AppException("Rejection reason is required")

    leave = db.query(Leave).filter(Leave.id == leave_id).first()

    if not leave:
        raise AppException("Leave not found")

    if leave.status == "REJECTED":
        raise AppException("Leave already rejected")

    allocation = db.query(LeaveAllocation).filter(
        LeaveAllocation.employee_id == leave.employee_id,
        LeaveAllocation.leave_type_id == leave.leave_type_id,
        LeaveAllocation.year == leave.start_date.year
    ).first()

    if not allocation:
        raise AppException("Leave allocation not found")

    # =========================
    # DECIMAL SAFE
    # =========================
    leave_days = Decimal(str(leave.no_of_days))

    # =========================
    # ALLOCATION CORRECTION
    # =========================
    if leave.status == "PENDING":

        if allocation.applied_leaves < leave_days:
            raise AppException("Invalid allocation state")

        allocation.applied_leaves -= leave_days

    elif leave.status == "APPROVED":

        if allocation.used_leaves < leave_days:
            raise AppException("Invalid allocation state")

        allocation.used_leaves -= leave_days

    # =========================
    # SAFETY (NO NEGATIVE)
    # =========================
    allocation.applied_leaves = max(allocation.applied_leaves, Decimal("0"))
    allocation.used_leaves = max(allocation.used_leaves, Decimal("0"))

    # =========================
    # LEAVE UPDATE
    # =========================
    leave.status = "REJECTED"
    leave.rejected_by = rejected_by
    leave.rejected_at = datetime.now(timezone.utc)
    leave.rejection_reason = reason

    db.commit()
    db.refresh(leave)

    # =========================
    # EMAIL
    # =========================
    user = db.query(User).filter(User.employee_id == leave.employee_id).first()

    if user and user.email:
        cc_list = leave.cc_emails.split(",") if leave.cc_emails else []
        send_reject_email(user.email, leave, cc_list, reason)

    return {"message": "Leave rejected successfully"}


def get_all_leaves(db: Session):

    emp = aliased(Employee)
    manager = aliased(Employee)

    records = (
        db.query(
            Leave,
            emp.first_name,
            emp.last_name,
            emp.employee_code,
            manager.first_name,
            manager.last_name,
            LeaveType.name
        )
        .join(emp, emp.id == Leave.employee_id)
        .outerjoin(manager, manager.id == Leave.reporting_employee_id)
        .join(LeaveType, LeaveType.id == Leave.leave_type_id)
        .all()
    )

    result = []

    for row in records:
        leave = row[0]

        data = {
            column.name: getattr(leave, column.name)
            for column in leave.__table__.columns
        }

        data.update({
            "employee_name": f"{row[1]} {row[2]}",
            "employee_code": row[3],

            "reporting_manager_name": (
                f"{row[4]} {row[5]}" if row[4] else None
            ),

            "leave_type_name": row[6]
        })

        result.append(data)

    return result



def get_leaves_by_employee(db: Session, employee_id: int):

    emp = aliased(Employee)
    manager = aliased(Employee)

    records = (
        db.query(
            Leave,
            emp.first_name,
            emp.last_name,
            emp.employee_code,
            manager.first_name,
            manager.last_name,
            LeaveType.name
        )
        .join(emp, emp.id == Leave.employee_id)
        .outerjoin(manager, manager.id == Leave.reporting_employee_id)
        .join(LeaveType, LeaveType.id == Leave.leave_type_id)
        .filter(Leave.employee_id == employee_id)
        .all()
    )

    if not records:
        raise AppException("No leaves found")

    result = []

    for row in records:
        leave = row[0]

        data = {
            column.name: getattr(leave, column.name)
            for column in leave.__table__.columns
        }

        data.update({
            "employee_name": f"{row[1]} {row[2]}",
            "employee_code": row[3],

            "reporting_manager_name": (
                f"{row[4]} {row[5]}" if row[4] else None
            ),

            "leave_type_name": row[6]
        })

        result.append(data)

    return result