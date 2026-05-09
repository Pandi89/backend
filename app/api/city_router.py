from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.schemas.city import *
from app.services.city_service import *

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
def create(data: CityCreate, db: Session = Depends(get_db)):
    return create_city(db, data)


@router.get("/")
def get_all(db: Session = Depends(get_db)):
    return get_all_cities(db)

@router.get("/base-locations")
def get_base_locations_api(db: Session = Depends(get_db)):
    return get_base_locations(db)


@router.get("/{id}")
def get(id: int, db: Session = Depends(get_db)):
    return get_city(db, id)


@router.put("/{id}")
def update(id: int, data: CityUpdate, db: Session = Depends(get_db)):
    return update_city(db, id, data)


@router.delete("/{id}")
def delete(id: int, db: Session = Depends(get_db)):
    return soft_delete_city(db, id)