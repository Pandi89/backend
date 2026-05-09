from fastapi import APIRouter, Depends, Body
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
from app.services.employee_service import (
    create_employee,
    get_all_employees,
    get_employee_by_id,
    update_employee,
    soft_delete_employee,
    get_manager_details_by_employee_code
)
from app.core.response import success_response
from app.utils.serializer import serialize_employee, serialize_employee_record

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/")
def create_employee_api(payload: EmployeeCreate, db: Session = Depends(get_db)):
    emp = create_employee(db, payload)
    return success_response(serialize_employee(emp), "Employee created successfully")


@router.get("/")
def get_all_employees_api(db: Session = Depends(get_db)):
    emps = get_all_employees(db)
    return success_response([serialize_employee(e) for e in emps])


@router.get("/{id}")
def get_employee_api(id: int, db: Session = Depends(get_db)):
    emp = get_employee_by_id(db, id)
    return success_response(serialize_employee_record(emp))


@router.put("/{id}")
def update_employee_api(
    id: int,
    payload: EmployeeUpdate = Body(...),
    db: Session = Depends(get_db)
):
    emp = update_employee(db, id, payload)
    return success_response(serialize_employee(emp), "Employee updated successfully")


@router.delete("/{id}")
def delete_employee_api(id: int, db: Session = Depends(get_db)):
    soft_delete_employee(db, id)
    return success_response({}, "Employee deleted successfully (soft delete)")

@router.get("/manager/{employee_code}")
def get_manager(employee_code: str, db: Session = Depends(get_db)):
    data = get_manager_details_by_employee_code(db, employee_code)

    return success_response(
        data,
        "Manager details fetched successfully"
    )