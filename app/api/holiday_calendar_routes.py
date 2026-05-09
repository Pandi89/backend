from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.services.holiday_calendar_service import *
from app.schemas.holiday_calendar import *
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
def create_api(payload: HolidayCalendarCreate, db: Session = Depends(get_db)):
    return success_response(serialize(create(db, payload)))


@router.get("/")
def get_all_api(
    country_id: Optional[int] = None,
    city_id: Optional[int] = None,
    year: Optional[int] = None,
    db: Session = Depends(get_db)
):
    return success_response(
        get_filtered(db, country_id, city_id, year)
    )


@router.get("/{id}")
def get_api(id: int, db: Session = Depends(get_db)):
    return success_response(get_by_id(db, id))


@router.put("/{id}")
def update_api(id: int, payload: HolidayCalendarUpdate, db: Session = Depends(get_db)):
    return success_response(serialize(update(db, id, payload)))


@router.delete("/{id}")
def delete_api(id: int, db: Session = Depends(get_db)):
    return success_response(
        serialize(soft_delete(db, id)),
        "Holiday calendar deactivated successfully"
    )