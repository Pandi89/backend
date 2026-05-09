from sqlalchemy.orm import Session

from app.db.models.project import Project
from app.db.models.project_task import ProjectTask
from app.core.exceptions import AppException
import logging

logger = logging.getLogger(__name__)


# =========================
# CREATE
# =========================
def create_task(db: Session, payload):

    exists = db.query(ProjectTask).filter(
        ProjectTask.project_id == payload.project_id,
        ProjectTask.task_name.ilike(payload.task_name),
        ProjectTask.is_active == True
    ).first()

    if exists:
        raise AppException("Task already exists for this project")

    obj = ProjectTask(**payload.dict())

    db.add(obj)
    db.commit()
    db.refresh(obj)

    logger.info(f"Task created: {obj.task_name} (Project {obj.project_id})")

    return obj


# =========================
# GET ALL
# =========================
def get_all(db: Session):
    return db.query(ProjectTask).filter(ProjectTask.is_active == True).all()


# =========================
# GET BY ID
# =========================
def get_by_id(db: Session, id: int):
    obj = db.query(ProjectTask).filter(ProjectTask.id == id).first()

    if not obj:
        raise AppException("Task not found")

    return obj


# =========================
# UPDATE
# =========================
def update_task(db: Session, id: int, payload):

    obj = db.query(ProjectTask).filter(ProjectTask.id == id).first()

    if not obj:
        raise AppException("Task not found")

    for k, v in payload.dict(exclude_unset=True).items():
        setattr(obj, k, v)

    db.commit()
    db.refresh(obj)

    logger.info(f"Task updated: {id}")

    return obj


# =========================
# SOFT DELETE
# =========================
def soft_delete(db: Session, id: int):

    obj = db.query(ProjectTask).filter(ProjectTask.id == id).first()

    if not obj:
        raise AppException("Task not found")

    if not obj.is_active:
        raise AppException("Task already inactive")

    obj.is_active = False

    db.commit()
    db.refresh(obj)

    logger.info(f"Task deactivated: {id}")

    return obj


# =========================
# GET TASKS BY PROJECT ID
# =========================
def get_tasks_by_project(db: Session, project_id: int):

    # Optional validation
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.is_active == True
    ).first()

    if not project:
        raise AppException("Project not found or inactive")

    tasks = db.query(ProjectTask).filter(
        ProjectTask.project_id == project_id,
        ProjectTask.is_active == True
    ).order_by(ProjectTask.task_name).all()

    return [
        {
            "task_id": t.id,
            "task_name": t.task_name,
            "description": t.description
        }
        for t in tasks
    ]