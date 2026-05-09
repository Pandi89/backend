from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional

from app.db.session import SessionLocal
from app.services.weekend_config_service import *
from app.schemas.weekend_config import *
from app.core.response import success_response
from app.utils.serializer import serialize

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# CREATE
@router.post("/")
def create_api(payload: WeekendConfigCreate, db: Session = Depends(get_db)):
    return success_response(serialize(create(db, payload)))


# GET ALL + FILTER
@router.get("/")
def get_all_api(
    country_id: Optional[int] = None,
    location_id: Optional[int] = None,
    year: Optional[int] = None,
    db: Session = Depends(get_db)
):
    return success_response(
        get_by_filter(db, country_id, location_id, year)
    )


# GET BY ID
@router.get("/{id}")
def get_api(id: int, db: Session = Depends(get_db)):
    return success_response(get_by_id(db, id))


# UPDATE (PATCH style)
@router.patch("/{id}")
def update_api(id: int, payload: WeekendConfigUpdate, db: Session = Depends(get_db)):
    return success_response(serialize(update(db, id, payload)))


# SOFT DELETE
@router.delete("/{id}")
def delete_api(id: int, db: Session = Depends(get_db)):
    return success_response(
        serialize(soft_delete(db, id)),
        "Weekend config deactivated successfully"
    )