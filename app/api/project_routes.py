from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.project_service import *
from app.schemas.project import *
from app.core.response import success_response
from app.utils.serializer import serialize

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/filter")
def filter_project_api(payload: ProjectFilter, db: Session = Depends(get_db)):

    data = filter_projects(db, payload)

    return success_response([serialize(p) for p in data])

@router.post("/")
def create(payload: ProjectCreate, db: Session = Depends(get_db)):
    return success_response(create_project(db, payload), "Project created")


@router.get("/")
def get_all(db: Session = Depends(get_db)):
    return success_response(get_all_projects(db))


@router.get("/{id}")
def get_by_id(id: int, db: Session = Depends(get_db)):
    return success_response(get_project_by_id(db, id))


@router.put("/{id}")
def update(id: int, payload: ProjectUpdate, db: Session = Depends(get_db)):
    return success_response(update_project(db, id, payload), "Project updated")