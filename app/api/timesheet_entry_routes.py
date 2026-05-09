from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.schemas.timesheet_entry import *
from app.services.timesheet_entry_service import *
from app.core.response import success_response

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =========================
# SAVE
# =========================
@router.post("/save")
def save_api(payload: TimesheetSaveRequest, db: Session = Depends(get_db)):
    return success_response(save_timesheet(db, payload))

@router.post("/save-submit")
def save_and_submit_api(payload: TimesheetSaveRequest, db: Session = Depends(get_db)):
    return success_response(
        save_and_submit_timesheet(db, payload),
        "Timesheet saved & submitted"
    )


# =========================
# GET GRID
# =========================
@router.get("/{timesheet_id}")
def get_api(timesheet_id: int, db: Session = Depends(get_db)):
    return success_response(get_timesheet_grid(db, timesheet_id))


@router.post("/generate-auto")
def generate_auto_entries(
    year: int = None,
    month: int = None,
    db: Session = Depends(get_db)
):
    generate_timesheet_entries(db, year, month)

    return success_response(
        {"year": year, "month": month},
        "Auto entries generated"
    )


# =========================
# SUBMIT
# =========================
@router.post("/submit/{id}")
def submit_api(id: int, db: Session = Depends(get_db)):
    return success_response(submit_timesheet(db, id))


# =========================
# APPROVE
# =========================
@router.post("/approve/{id}")
def approve_api(id: int, payload: TimesheetApprove, db: Session = Depends(get_db)):
    return success_response(approve_timesheet(db, id, payload.approver_id))


# =========================
# REJECT
# =========================
@router.post("/reject/{id}")
def reject_api(id: int, payload: TimesheetReject, db: Session = Depends(get_db)):
    return success_response(
        reject_timesheet(db, id, payload.rejected_by, payload.reason)
    )
