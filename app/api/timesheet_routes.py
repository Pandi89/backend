from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.core.response import success_response
from app.services.timesheet_service import *
from app.schemas.timesheet_action import BulkApproveRequest
from app.schemas.timesheet_entry import TimesheetSaveRequest

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/generate")
def trigger_timesheet(
    year: int = None,
    month: int = None,
    db: Session = Depends(get_db)
):
    result = generate_timesheets(db, year, month)
    return success_response(result, "Timesheets generated successfully")


# =========================
# GET ALL
# =========================
@router.get("/")
def get_all_api(db: Session = Depends(get_db)):
    return success_response(get_all_timesheets(db))


# =========================
# GET BY EMPLOYEE
# =========================
@router.get("/employee/{employee_id}")
def get_by_employee_api(employee_id: int, db: Session = Depends(get_db)):
    return success_response(get_timesheets_by_employee(db, employee_id))


# =========================
# GET BY EMPLOYEE + MONTH + YEAR
# =========================
@router.get("/employee/{employee_id}/filter")
def get_by_emp_month_api(
    employee_id: int,
    year: int,
    month: int,
    db: Session = Depends(get_db)
):
    return success_response(
        get_timesheets_by_emp_month(db, employee_id, year, month)
    )


# =========================
# GET FOR APPROVER (ALL)
# =========================
@router.get("/approver/{approver_id}")
def get_for_approver_api(approver_id: int, db: Session = Depends(get_db)):
    return success_response(
        get_timesheets_for_approver(db, approver_id)
    )


# =========================
# GET PENDING ONLY
# =========================
@router.get("/approver/{approver_id}/pending")
def get_pending_api(approver_id: int, db: Session = Depends(get_db)):
    return success_response(
        get_pending_for_approver(db, approver_id)
    )


# =========================
# BULK APPROVE
# =========================
@router.post("/bulk-approve")
def bulk_approve_api(payload: BulkApproveRequest, db: Session = Depends(get_db)):
    return success_response(
        bulk_approve_timesheets(db, payload),
        "Bulk approval processed"
    )