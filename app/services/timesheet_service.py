from datetime import date, timezone, datetime
import calendar
from sqlalchemy.orm import Session
from app.db.models.employee import Employee
from app.db.models.timesheet import Timesheet
from app.core.exceptions import AppException

import logging

logger = logging.getLogger(__name__)


def generate_timesheets(db: Session, year: int = None, month: int = None):

    today = date.today()

    year = year if year else today.year
    month = month if month else today.month

    if month < 1 or month > 12:
        raise AppException("Invalid month")

    cal = calendar.monthcalendar(year, month)
    total_weeks = len(cal)

    employees = db.query(Employee).filter(
        Employee.is_timesheet == True,
        Employee.is_active == True
    ).all()

    created_count = 0

    for emp in employees:
        for week in range(1, total_weeks + 1):

            exists = db.query(Timesheet).filter(
                Timesheet.employee_id == emp.id,
                Timesheet.year == year,
                Timesheet.month == month,
                Timesheet.week == week
            ).first()

            if not exists:
                ts = Timesheet(
                    employee_id=emp.id,
                    year=year,
                    month=month,
                    week=week,
                    status="DRAFT",
                    created_by=emp.id
                )
                db.add(ts)
                created_count += 1

    db.commit()

    return {
        "year": year,
        "month": month,
        "weeks": total_weeks,
        "records_created": created_count
    }


# =========================
# GET ALL TIMESHEETS
# =========================
def get_all_timesheets(db: Session):
    records = db.query(Timesheet).all()

    result = []

    for ts in records:
        result.append({
            "id": ts.id,
            "employee_id": ts.employee_id,
            "year": ts.year,
            "month": ts.month,
            "week": ts.week,
            "status": ts.status,
            "total_hours": float(ts.total_hours or 0)
        })

    return result


# =========================
# GET BY EMPLOYEE ID
# =========================
def get_timesheets_by_employee(db: Session, employee_id: int):

    records = db.query(Timesheet).filter(
        Timesheet.employee_id == employee_id
    ).all()

    if not records:
        raise AppException("No timesheets found for employee")

    return [
        {
            "id": ts.id,
            "year": ts.year,
            "month": ts.month,
            "week": ts.week,
            "status": ts.status,
            "total_hours": float(ts.total_hours or 0)
        }
        for ts in records
    ]


# =========================
# GET BY EMPLOYEE + MONTH + YEAR
# =========================
def get_timesheets_by_emp_month(db: Session, employee_id: int, year: int, month: int):

    records = db.query(Timesheet).filter(
        Timesheet.employee_id == employee_id,
        Timesheet.year == year,
        Timesheet.month == month
    ).all()

    if not records:
        raise AppException("No timesheets found")

    return [
        {
            "timesheet_id": ts.id,   # 🔥 important for entries API
            "week": ts.week,
            "status": ts.status,
            "total_hours": float(ts.total_hours or 0)
        }
        for ts in records
    ]


def get_timesheets_for_approver(db: Session, approver_id: int):

    records = db.query(Timesheet).filter(
        (
            (Timesheet.approver_id == approver_id) |   # assigned to manager
            (Timesheet.approved_by == approver_id) |
            (Timesheet.rejected_by == approver_id)
        )
    ).all()

    if not records:
        return []

    result = []

    for ts in records:

        emp = db.query(Employee).filter(Employee.id == ts.employee_id).first()

        result.append({
            "timesheet_id": ts.id,
            "employee_id": ts.employee_id,
            "employee_name": f"{emp.first_name} {emp.last_name}" if emp else None,
            "year": ts.year,
            "month": ts.month,
            "week": ts.week,
            "status": ts.status,
            "total_hours": float(ts.total_hours or 0),
            "submitted_at": ts.submitted_at,
            "approved_by": ts.approved_by,
            "rejected_by": ts.rejected_by
        })

    return result



def get_pending_for_approver(db: Session, approver_id: int):

    records = db.query(Timesheet).filter(
        Timesheet.approver_id == approver_id,
        Timesheet.status == "SUBMITTED"
    ).all()

    return [
        {
            "timesheet_id": ts.id,
            "employee_id": ts.employee_id,
            "week": ts.week,
            "status": ts.status
        }
        for ts in records
    ]



def bulk_approve_timesheets(db, payload):

    if not payload.timesheet_ids:
        raise AppException("No timesheet IDs provided")

    success_ids = []
    failed = []

    # Fetch all in one query
    timesheets = db.query(Timesheet).filter(
        Timesheet.id.in_(payload.timesheet_ids)
    ).all()

    ts_map = {ts.id: ts for ts in timesheets}

    for ts_id in payload.timesheet_ids:

        ts = ts_map.get(ts_id)

        if not ts:
            failed.append({"id": ts_id, "reason": "Not found"})
            continue

        # =========================
        # STATUS VALIDATION
        # =========================
        if ts.status != "SUBMITTED":
            failed.append({
                "id": ts_id,
                "reason": f"Invalid status: {ts.status}"
            })
            continue

        # =========================
        # APPROVE
        # =========================
        ts.status = "APPROVED"
        ts.approved_by = payload.approver_id   # 👈 use existing column
        ts.approved_at = datetime.now(timezone.utc)

        success_ids.append(ts_id)

    db.commit()

    logger.info(
        f"Bulk approve by {payload.approver_id} | Success: {len(success_ids)}"
    )

    return {
        "approved": success_ids,
        "failed": failed,
        "total_requested": len(payload.timesheet_ids),
        "total_approved": len(success_ids)
    }