from datetime import date, datetime, timezone
import calendar
from sqlalchemy.orm import Session
from app.db.models.timesheet import Timesheet
from app.db.models.timesheet_entry import TimesheetEntry
from app.db.models.weekend_config import WeekendConfig
from app.db.models.holiday_calendar import HolidayCalendar
from app.db.models.project_task import ProjectTask
from app.db.models.employee import Employee
from app.db.models.project import Project
from app.core.exceptions import AppException
import logging
from decimal import Decimal
from collections import defaultdict
from app.db.models.leave import Leave


logger = logging.getLogger(__name__)


INTERNAL_PROJECT_ID = 1


def get_task_id(db, task_name):
    task = db.query(ProjectTask).filter(
        ProjectTask.project_id == INTERNAL_PROJECT_ID,
        ProjectTask.task_name == task_name,
        ProjectTask.is_active == True
    ).first()

    if not task:
        raise AppException(f"{task_name} task not found")

    return task.id


def generate_timesheet_entries(db: Session, year: int = None, month: int = None):

    today = date.today()
    year = year or today.year
    month = month or today.month

    # =========================
    # TASK IDS
    # =========================
    week_off_task_id = get_task_id(db, "Week Off")
    holiday_task_id = get_task_id(db, "Public Holiday")
    leave_task_id = get_task_id(db, "Leave")

    timesheets = db.query(Timesheet).filter(
        Timesheet.year == year,
        Timesheet.month == month
    ).all()

    cal = calendar.monthcalendar(year, month)

    for ts in timesheets:

        employee = db.query(Employee).filter(
            Employee.id == ts.employee_id
        ).first()

        if not employee or not employee.base_location_id:
            continue

        location_id = employee.base_location_id

        week_data = cal[ts.week - 1]

        for day in week_data:
            if day == 0:
                continue

            work_date = date(year, month, day)
            weekday = work_date.weekday()

            # =========================
            # HOLIDAY
            # =========================
            is_holiday = db.query(HolidayCalendar).filter(
                HolidayCalendar.city_id == location_id,
                HolidayCalendar.holiday_date == work_date,
                HolidayCalendar.year == year,
                HolidayCalendar.is_active == True
            ).first() is not None

            # =========================
            # WEEKEND
            # =========================
            is_weekend = db.query(WeekendConfig).filter(
                WeekendConfig.location_id == location_id,
                WeekendConfig.year == year,
                WeekendConfig.day_of_week == (weekday + 1) % 7,
                WeekendConfig.is_active == True
            ).first() is not None

            # =========================
            # LEAVE CHECK
            # =========================
            leave = db.query(Leave).filter(
                Leave.employee_id == employee.id,
                Leave.status == "APPROVED",
                Leave.start_date <= work_date,
                Leave.end_date >= work_date
            ).first()

            project_id = None
            task_id = None
            hours = 8

            # =========================
            # PRIORITY LOGIC
            # =========================
            if is_holiday:
                project_id = INTERNAL_PROJECT_ID
                task_id = holiday_task_id
                hours = 8

            elif is_weekend:
                project_id = INTERNAL_PROJECT_ID
                task_id = week_off_task_id
                hours = 8

            elif leave:
                project_id = INTERNAL_PROJECT_ID
                task_id = leave_task_id

                if leave.is_half_day:
                    hours = 4
                else:
                    hours = 8

            else:
                continue  # working day skip

            # =========================
            # CHECK EXISTING
            # =========================
            exists = db.query(TimesheetEntry).filter(
                TimesheetEntry.timesheet_id == ts.id,
                TimesheetEntry.work_date == work_date,
                TimesheetEntry.project_id == project_id,
                TimesheetEntry.task_id == task_id
            ).first()

            if exists:
                continue

            # =========================
            # INSERT
            # =========================
            entry = TimesheetEntry(
                timesheet_id=ts.id,
                work_date=work_date,
                project_id=project_id,
                task_id=task_id,
                hours=hours,
                is_weekend=is_weekend,
                is_holiday=is_holiday
            )

            db.add(entry)

    db.commit()


def save_timesheet(db: Session, payload):

    # =========================
    # FETCH TIMESHEET
    # =========================
    ts = db.query(Timesheet).filter(
        Timesheet.id == payload.timesheet_id
    ).first()

    if not ts:
        raise AppException("Timesheet not found")

    # =========================
    # LOCK CHECK
    # =========================
    if ts.status != "DRAFT":
        raise AppException("Timesheet is locked. Cannot edit")

    # =========================
    # DUPLICATE CHECK (UI BUG FIX)
    # =========================
    seen = set()
    for row in payload.rows:
        for day in row.days:
            key = (
                payload.timesheet_id,
                str(day.work_date),
                row.project_id,
                row.task_id
            )
            if key in seen:
                raise AppException(
                    f"Duplicate entry for {day.work_date} (project {row.project_id}, task {row.task_id})"
                )
            seen.add(key)

    # =========================
    # FETCH ALL EXISTING ENTRIES (OPTIMIZED)
    # =========================
    existing_entries = db.query(TimesheetEntry).filter(
        TimesheetEntry.timesheet_id == payload.timesheet_id
    ).all()

    existing_map = {
        (e.work_date, e.project_id, e.task_id): e
        for e in existing_entries
    }

    # =========================
    # VALIDATION STORAGE
    # =========================
    day_totals = defaultdict(Decimal)

    # =========================
    # PROCESS ROWS
    # =========================
    for row in payload.rows:
        for day in row.days:

            hours = Decimal(str(day.hours or 0))
            key = (day.work_date, row.project_id, row.task_id)

            existing = existing_map.get(key)

            # =========================
            # PREVENT EDIT WEEKEND/HOLIDAY
            # =========================
            if existing and (existing.is_weekend or existing.is_holiday):
                continue

            # =========================
            # DELETE IF HOURS = 0
            # =========================
            if hours == 0:
                if existing:
                    db.delete(existing)
                continue

            # =========================
            # UPDATE
            # =========================
            if existing:
                existing.hours = hours
                existing.remarks = day.remarks

            # =========================
            # INSERT
            # =========================
            else:
                entry = TimesheetEntry(
                    timesheet_id=payload.timesheet_id,
                    work_date=day.work_date,
                    project_id=row.project_id,
                    task_id=row.task_id,
                    hours=hours,
                    remarks=day.remarks,
                    is_weekend=False,
                    is_holiday=False
                )
                db.add(entry)

            # =========================
            # DAY TOTAL
            # =========================
            day_totals[day.work_date] += hours

    # =========================
    # VALIDATION (PER DAY MAX 24)
    # =========================
    for d, total in day_totals.items():
        if total > Decimal("24"):
            raise AppException(f"Exceeded 24 hours on {d}")

    # =========================
    # VALIDATION (WORKING DAY = 8 HRS)
    # =========================
    for d, total in day_totals.items():

        sample = db.query(TimesheetEntry).filter(
            TimesheetEntry.timesheet_id == payload.timesheet_id,
            TimesheetEntry.work_date == d
        ).first()

        if not sample:
            continue

        if sample.is_weekend or sample.is_holiday:
            continue

        if total != Decimal("8"):
            raise AppException(f"{d} must have exactly 8 hours (current: {total})")

    # =========================
    # CALCULATE TOTAL HOURS
    # =========================
    total_sum = sum([
        Decimal(str(e.hours or 0))
        for e in db.query(TimesheetEntry).filter(
            TimesheetEntry.timesheet_id == payload.timesheet_id
        ).all()
    ])

    ts.total_hours = total_sum

    # =========================
    # SAVE
    # =========================
    db.commit()

    logger.info(f"Timesheet {payload.timesheet_id} saved | Total: {total_sum}")

    return {
        "message": "Timesheet saved successfully",
        "total_hours": float(total_sum)
    }



def get_timesheet_grid(db: Session, timesheet_id: int):

    entries = db.query(TimesheetEntry).filter(
        TimesheetEntry.timesheet_id == timesheet_id
    ).all()

    if not entries:
        return []

    result = {}

    for e in entries:

        key = (e.project_id, e.task_id)

        if key not in result:

            project = db.query(Project).filter(Project.id == e.project_id).first()
            task = db.query(ProjectTask).filter(ProjectTask.id == e.task_id).first()

            result[key] = {
                "project_id": e.project_id,
                "project_name": project.project_name if project else None,
                "task_id": e.task_id,
                "task_name": task.task_name if task else None,
                "days": {}
            }

        result[key]["days"][str(e.work_date)] = float(e.hours or 0)

    return list(result.values())


def validate_timesheet(db: Session, timesheet_id: int):

    entries = db.query(TimesheetEntry).filter(
        TimesheetEntry.timesheet_id == timesheet_id
    ).all()

    if not entries:
        raise AppException("No entries found")

    day_totals = defaultdict(Decimal)
    week_total = Decimal("0")

    for e in entries:
        hrs = Decimal(e.hours or 0)
        day_totals[e.work_date] += hrs
        week_total += hrs

    # PER DAY VALIDATION
    for d, total in day_totals.items():
        if total > Decimal("24"):
            raise AppException(f"Exceeded 24 hrs on {d}")

    # WEEK VALIDATION (optional rule)
    if week_total > Decimal("168"):
        raise AppException("Weekly hours exceeded (168 hrs max)")

    return {
        "week_total": float(week_total),
        "day_totals": {str(k): float(v) for k, v in day_totals.items()}
    }



# =========================
# SUBMIT (LOCK)
# =========================
def submit_timesheet(db: Session, timesheet_id: int):

    ts = db.query(Timesheet).filter(Timesheet.id == timesheet_id).first()

    if not ts:
        raise AppException("Timesheet not found")

    # allow REJECTED also
    if ts.status not in ["DRAFT", "REJECTED"]:
        raise AppException("Only draft or rejected timesheet can be submitted")

    # VALIDATE
    validation = validate_timesheet(db, timesheet_id)

    ts.status = "SUBMITTED"
    ts.submitted_at = datetime.now(timezone.utc)

    # 🔥 clear reject fields (important)
    ts.rejected_by = None
    ts.rejected_at = None
    ts.rejection_reason = None

    db.commit()
    db.refresh(ts)

    return {
        "message": "Submitted successfully",
        "validation": validation
    }


# =========================
# APPROVE
# =========================
def approve_timesheet(db: Session, timesheet_id: int, approver_id: int):

    if not approver_id:
        raise AppException("Approver id required")

    ts = db.query(Timesheet).filter(Timesheet.id == timesheet_id).first()

    if not ts:
        raise AppException("Timesheet not found")

    if ts.status != "SUBMITTED":
        raise AppException("Only submitted timesheet can be approved")

    ts.status = "APPROVED"
    ts.approved_by = approver_id
    ts.approved_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(ts)

    logger.info(f"Timesheet {timesheet_id} approved by {approver_id}")

    return {"message": "Timesheet approved"}


# =========================
# REJECT
# =========================
def reject_timesheet(db: Session, timesheet_id: int, rejected_by: int, reason: str):

    if not rejected_by:
        raise AppException("Rejected by required")

    ts = db.query(Timesheet).filter(Timesheet.id == timesheet_id).first()

    if not ts:
        raise AppException("Timesheet not found")

    if ts.status not in ["SUBMITTED"]:
        raise AppException("Only submitted timesheet can be rejected")

    ts.status = "REJECTED"
    ts.rejected_by = rejected_by
    ts.rejected_at = datetime.now(timezone.utc)
    ts.rejection_reason = reason

    db.commit()
    db.refresh(ts)

    logger.info(f"Timesheet {timesheet_id} rejected")

    return {"message": "Timesheet rejected"}


def save_and_submit_timesheet(db: Session, payload):

    # STEP 1: SAVE
    save_result = save_timesheet(db, payload)

    # STEP 2: SUBMIT
    submit_result = submit_timesheet(db, payload.timesheet_id)

    return {
        "message": "Timesheet saved and submitted",
        "save": save_result,
        "submit": submit_result
    }