from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.client_service import *
from app.schemas.client import *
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
def create(payload: ClientCreate, db: Session = Depends(get_db)):
    return success_response(serialize(create_client(db, payload)))


@router.get("/")
def get_all(db: Session = Depends(get_db)):
    return success_response([serialize(c) for c in get_all_clients(db)])


@router.get("/{id}")
def get_by_id(id: int, db: Session = Depends(get_db)):
    return success_response(serialize(get_client_by_id(db, id)))


@router.put("/{id}")
def update(id: int, payload: ClientUpdate, db: Session = Depends(get_db)):
    return success_response(serialize(update_client(db, id, payload)))


@router.delete("/{id}")
def delete(id: int, db: Session = Depends(get_db)):
    return success_response(
        serialize(soft_delete_client(db, id)),
        "Client deactivated successfully"
    )