from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.leave_service import *
from app.schemas.leave import *
from app.core.response import success_response

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/")
def apply(payload: LeaveCreate, db: Session = Depends(get_db)):
    return success_response(apply_leave(db, payload), "Leave applied")

@router.get("/")
def get_all_api(db: Session = Depends(get_db)):
    return success_response(get_all_leaves(db))

@router.post("/approve/{leave_id}")
def approve(
    leave_id: int,
    payload: LeaveApprove,
    db: Session = Depends(get_db)
):
    return success_response(
        approve_leave(db, leave_id, payload.approver_id)
    )


@router.post("/reject/{leave_id}")
def reject(
    leave_id: int,
    payload: LeaveReject,
    db: Session = Depends(get_db)
):
    return success_response(
        reject_leave(db, leave_id, payload.rejected_by, payload.reason)
    )


@router.get("/employee/{employee_id}")
def get_by_employee(employee_id: int, db: Session = Depends(get_db)):
    return success_response(get_leaves_by_employee(db, employee_id))