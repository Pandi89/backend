from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.leave_type_service import *
from app.schemas.leave_type import *
from app.utils.serializer import serialize
from app.core.response import success_response

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/")
def create_api(payload: LeaveTypeCreate, db: Session = Depends(get_db)):
    return success_response(serialize(create(db, payload)))


@router.get("/")
def get_all_api(db: Session = Depends(get_db)):
    return success_response([serialize(x) for x in get_all(db)])


@router.get("/{id}")
def get_api(id: int, db: Session = Depends(get_db)):
    return success_response(serialize(get_by_id(db, id)))


@router.put("/{id}")
def update_api(id: int, payload: LeaveTypeUpdate, db: Session = Depends(get_db)):
    return success_response(serialize(update(db, id, payload)))


@router.delete("/{id}")
def delete_api(id: int, db: Session = Depends(get_db)):
    return success_response(
        serialize(soft_delete(db, id)),
        "Leave type deactivated successfully"
    )