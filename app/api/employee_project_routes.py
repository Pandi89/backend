from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.employee_project_service import *
from app.schemas.employee_project import *
from app.core.response import success_response
from app.utils.serializer import serialize

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/search")
def filter_api(
    employee_id: int = None,
    project_id: int = None,
    assigned_date: str = None,
    allocation_start_date: str = None,
    allocation_end_date: str = None,
    expected_release_date: str = None,
    actual_release_date: str = None,
    status: str = None,
    db: Session = Depends(get_db)
):
    filters = EmployeeProjectFilter(
        employee_id=employee_id,
        project_id=project_id,
        assigned_date=assigned_date,
        allocation_start_date=allocation_start_date,
        allocation_end_date=allocation_end_date,
        expected_release_date=expected_release_date,
        actual_release_date=actual_release_date,
        status=status
    )

    result = filter_employee_projects(db, filters)

    return success_response(result)

@router.post("/")
def create_api(payload: EmployeeProjectCreate, db: Session = Depends(get_db)):
    return success_response(serialize(create_employee_project(db, payload)))


@router.get("/")
def get_all_api(db: Session = Depends(get_db)):
    return success_response(get_all(db))


@router.get("/{id}")
def get_api(id: int, db: Session = Depends(get_db)):
    return success_response(get_by_id(db, id))


@router.put("/{id}")
def update_api(id: int, payload: EmployeeProjectUpdate, db: Session = Depends(get_db)):
    return success_response(serialize(update(db, id, payload)))


@router.delete("/{id}")
def delete_api(id: int, user_id: int, db: Session = Depends(get_db)):
    return success_response(
        serialize(soft_delete(db, id, user_id)),
        "Employee released successfully"
    )
