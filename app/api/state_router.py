from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.schemas.state import *
from app.services.state_service import *

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
def create(data: StateCreate, db: Session = Depends(get_db)):
    return create_state(db, data)


@router.get("/")
def get_all(db: Session = Depends(get_db)):
    return get_all_states(db)


@router.get("/{id}")
def get(id: int, db: Session = Depends(get_db)):
    return get_state(db, id)


@router.put("/{id}")
def update(id: int, data: StateUpdate, db: Session = Depends(get_db)):
    return update_state(db, id, data)


@router.delete("/{id}")
def delete(id: int, db: Session = Depends(get_db)):
    return soft_delete_state(db, id)