from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.schemas.country import *
from app.services.country_service import *

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
def create(data: CountryCreate, db: Session = Depends(get_db)):
    return create_country(db, data)

@router.get("/")
def get_all(db: Session = Depends(get_db)):
    return get_all_countries(db)

@router.get("/{id}")
def get(id: int, db: Session = Depends(get_db)):
    return get_country(db, id)

@router.put("/{id}")
def update(id: int, data: CountryUpdate, db: Session = Depends(get_db)):
    return update_country(db, id, data)

@router.delete("/{id}")
def delete(id: int, db: Session = Depends(get_db)):
    return soft_delete_country(db, id)