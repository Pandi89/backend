from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.leave_allocation_service import *
from app.schemas.leave_allocation import *
from app.core.response import success_response
from datetime import datetime

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =========================
# CREATE
# =========================
@router.post("/")
def create_api(payload: LeaveAllocationCreate, db: Session = Depends(get_db)):
    return success_response(
        create_leave_allocation(db, payload),
        "Leave allocation created"
    )


# Allocate for ALL employees (Scheduler API)
@router.post("/allocate-all")
def allocate_all(year: int = None, db: Session = Depends(get_db)):
    year = year or datetime.now().year

    user_id = 1  # TODO: replace with logged-in user

    result = allocate_leaves_for_all_employees(db, year, user_id)

    return success_response(result, "Leave allocated for all employees")

# =========================
# GET BY EMPLOYEE ID
# =========================
@router.get("/employee/{employee_id}")
def get_by_employee(employee_id: int, year: int, db: Session = Depends(get_db)):
    return success_response(
        get_by_employee_id(db, employee_id, year),
        "Leave allocation fetched"
    )


# =========================
# GET BY ID
# =========================
@router.get("/{id}")
def get_api(id: int, db: Session = Depends(get_db)):
    return success_response(get_by_id(db, id))


# =========================
# UPDATE
# =========================
@router.put("/{id}")
def update_api(id: int, payload: LeaveAllocationUpdate, db: Session = Depends(get_db)):
    return success_response(
        update_leave_allocation(db, id, payload),
        "Updated successfully"
    )


@router.post("/allocate/{employee_id}")
def allocate_employee(employee_id: int, year: int = None, db: Session = Depends(get_db)):
    year = year or datetime.now().year

    user_id = 1  # TODO: replace with logged-in user

    result = allocate_leaves_for_employee(db, employee_id, year, user_id)

    return success_response(result, "Leave allocated for employee")
