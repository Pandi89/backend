from sqlalchemy.orm import Session
from datetime import date
from app.db.models.employee_project import EmployeeProject
from app.core.exceptions import AppException
import logging
from sqlalchemy import and_
from app.db.models.employee import Employee
from app.db.models.project import Project

logger = logging.getLogger(__name__)

def build_response(row):
    ep, emp, proj = row

    data = {
        column.name: getattr(ep, column.name)
        for column in ep.__table__.columns
    }

    data.update({
        "employee_name": f"{emp.first_name} {emp.last_name}" if emp else None,
        "project_name": proj.project_name if proj else None
    })

    return data

# =========================
# CREATE
# =========================
def create_employee_project(db: Session, payload):

    # overlap check
    exists = db.query(EmployeeProject).filter(
        EmployeeProject.employee_id == payload.employee_id,
        EmployeeProject.project_id == payload.project_id,
        EmployeeProject.allocation_start_date == payload.allocation_start_date,
        EmployeeProject.is_active == True
    ).first()

    if exists:
        raise AppException("Employee already allocated for this project and date")

    obj = EmployeeProject(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)

    logger.info(f"Employee {obj.employee_id} assigned to project {obj.project_id}")

    return obj


# =========================
# GET ALL
# =========================
def get_all(db: Session):
    rows = (
        db.query(EmployeeProject, Employee, Project)
        .outerjoin(Employee, Employee.id == EmployeeProject.employee_id)
        .outerjoin(Project, Project.id == EmployeeProject.project_id)
        .filter(EmployeeProject.is_active == True)
        .all()
    )

    return [build_response(row) for row in rows]


# =========================
# GET BY ID
# =========================
def get_by_id(db: Session, id: int):
    row = (
        db.query(EmployeeProject, Employee, Project)
        .outerjoin(Employee, Employee.id == EmployeeProject.employee_id)
        .outerjoin(Project, Project.id == EmployeeProject.project_id)
        .filter(EmployeeProject.id == id)
        .first()
    )

    if not row:
        raise AppException("Record not found")

    return build_response(row)


# =========================
# UPDATE
# =========================
def update(db: Session, id: int, payload):
    obj = db.query(EmployeeProject).filter_by(id=id).first()

    if not obj:
        raise AppException("Record not found")

    for k, v in payload.dict(exclude_unset=True).items():
        setattr(obj, k, v)

    db.commit()
    db.refresh(obj)

    logger.info(f"EmployeeProject {id} updated")

    return obj


# =========================
# SOFT DELETE (RELEASE)
# =========================
def soft_delete(db: Session, id: int, user_id: int):
    obj = db.query(EmployeeProject).filter_by(id=id).first()

    if not obj:
        raise AppException("Record not found")

    if not obj.is_active:
        raise AppException("Already deactivated")

    # 🔥 RELEASE LOGIC
    obj.is_active = False
    obj.status = "RELEASED"
    obj.actual_release_date = date.today()
    obj.deassigned_by = user_id

    db.commit()
    db.refresh(obj)

    logger.info(f"EmployeeProject {id} released")

    return obj


def filter_employee_projects(db: Session, filters):
    query = (
        db.query(EmployeeProject, Employee, Project)
        .outerjoin(Employee, Employee.id == EmployeeProject.employee_id)
        .outerjoin(Project, Project.id == EmployeeProject.project_id)
    )

    conditions = []

    if filters.employee_id:
        conditions.append(EmployeeProject.employee_id == filters.employee_id)

    if filters.project_id:
        conditions.append(EmployeeProject.project_id == filters.project_id)

    if filters.status:
        conditions.append(EmployeeProject.status == filters.status)

    if filters.assigned_date:
        conditions.append(EmployeeProject.assigned_date == filters.assigned_date)

    if filters.allocation_start_date:
        conditions.append(EmployeeProject.allocation_start_date == filters.allocation_start_date)

    if filters.allocation_end_date:
        conditions.append(EmployeeProject.allocation_end_date == filters.allocation_end_date)

    if filters.expected_release_date:
        conditions.append(EmployeeProject.expected_release_date == filters.expected_release_date)

    if filters.actual_release_date:
        conditions.append(EmployeeProject.actual_release_date == filters.actual_release_date)

    # always active
    conditions.append(EmployeeProject.is_active == True)

    if conditions:
        query = query.filter(and_(*conditions))

    rows = query.all()

    return [build_response(row) for row in rows]