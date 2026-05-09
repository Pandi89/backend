from sqlalchemy.orm import Session
from app.db.models.project import Project
from app.db.models.client import Client
from app.db.models.employee import Employee
from app.core.exceptions import AppException


def create_project(db: Session, payload):
    obj = Project(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def build_project_response(p, client, emp):
    project_data = {
        column.name: getattr(p, column.name)
        for column in p.__table__.columns
    }

    project_data.update({
        "client_name": client.client_name if client else None,
        "project_manager_name": (
            f"{emp.first_name} {emp.last_name}" if emp else None
        )
    })

    return project_data


def get_all_projects(db: Session):
    projects = db.query(Project).filter(Project.is_active == True).all()

    result = []

    for p in projects:
        client = db.query(Client).filter(Client.id == p.client_id).first()
        emp = db.query(Employee).filter(Employee.id == p.project_manager).first()

        result.append(build_project_response(p, client, emp))

    return result


def get_project_by_id(db: Session, id: int):
    p = db.query(Project).filter(Project.id == id).first()

    if not p:
        raise AppException("Project not found")

    client = db.query(Client).filter(Client.id == p.client_id).first()
    emp = db.query(Employee).filter(Employee.id == p.project_manager).first()

    return build_project_response(p, client, emp)


def update_project(db: Session, id: int, payload):
    p = db.query(Project).filter(Project.id == id).first()

    if not p:
        raise AppException("Project not found")

    if not p.is_active:
        raise AppException("Cannot update inactive project")

    for k, v in payload.dict(exclude_unset=True).items():
        setattr(p, k, v)

    db.commit()
    db.refresh(p)

    return p


def filter_projects(db: Session, filters):

    query = db.query(Project)

    if filters.project_code:
        query = query.filter(Project.project_code.ilike(f"%{filters.project_code}%"))

    if filters.project_name:
        query = query.filter(Project.project_name.ilike(f"%{filters.project_name}%"))

    if filters.client_id:
        query = query.filter(Project.client_id == filters.client_id)

    if filters.project_manager:
        query = query.filter(Project.project_manager == filters.project_manager)

    if filters.status:
        query = query.filter(Project.status == filters.status)

    if filters.is_active is not None:
        query = query.filter(Project.is_active == filters.is_active)

    # Date filters
    if filters.start_date_from:
        query = query.filter(Project.start_date >= filters.start_date_from)

    if filters.start_date_to:
        query = query.filter(Project.start_date <= filters.start_date_to)

    if filters.end_date_from:
        query = query.filter(Project.end_date >= filters.end_date_from)

    if filters.end_date_to:
        query = query.filter(Project.end_date <= filters.end_date_to)

    # Budget filters
    if filters.min_budget:
        query = query.filter(Project.budget_amount >= filters.min_budget)

    if filters.max_budget:
        query = query.filter(Project.budget_amount <= filters.max_budget)

    if filters.currency:
        query = query.filter(Project.currency == filters.currency)

    return query.all()