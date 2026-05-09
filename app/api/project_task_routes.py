from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.project_task_service import *
from app.schemas.project_task import *
from app.core.response import success_response
from app.utils.serializer import serialize

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/")
def create_api(payload: ProjectTaskCreate, db: Session = Depends(get_db)):
    return success_response(serialize(create_task(db, payload)))


@router.get("/")
def get_all_api(db: Session = Depends(get_db)):
    return success_response(serialize(get_all(db)))


@router.get("/{id}")
def get_api(id: int, db: Session = Depends(get_db)):
    return success_response(serialize(get_by_id(db, id)))


@router.put("/{id}")
def update_api(id: int, payload: ProjectTaskUpdate, db: Session = Depends(get_db)):
    return success_response(serialize(update_task(db, id, payload)))


@router.delete("/{id}")
def delete_api(id: int, db: Session = Depends(get_db)):
    return success_response(
        serialize(soft_delete(db, id)),
        "Task deactivated successfully"
    )


# =========================
# GET TASKS BY PROJECT
# =========================
@router.get("/project/{project_id}")
def get_by_project_api(project_id: int, db: Session = Depends(get_db)):
    return success_response(
        get_tasks_by_project(db, project_id)
    )