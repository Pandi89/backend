from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.business_unit_service import *
from app.schemas.business_unit import *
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
def create_api(payload: BusinessUnitCreate, db: Session = Depends(get_db)):
    return success_response(serialize(create(db, payload)), "Created")


@router.get("/")
def get_all_api(db: Session = Depends(get_db)):
    return success_response([serialize(x) for x in get_all(db)])


@router.get("/{id}")
def get_api(id: int, db: Session = Depends(get_db)):
    return success_response(serialize(get_by_id(db, id)))


@router.put("/{id}")
def update_api(id: int, payload: BusinessUnitUpdate, db: Session = Depends(get_db)):
    return success_response(serialize(update(db, id, payload)), "Updated")


@router.delete("/{id}")
def delete_api(id: int, db: Session = Depends(get_db)):
    return success_response(
        serialize(soft_delete(db, id)),
        "Business Unit deactivated successfully"
    )