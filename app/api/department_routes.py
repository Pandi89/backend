from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.department_service import *
from app.schemas.department import *
from app.core.response import success_response

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =========================
# CREATE
# =========================
@router.post("/")
def create_api(payload: DepartmentCreate, db: Session = Depends(get_db)):
    return success_response(create(db, payload), "Created")


# =========================
# GET ALL
# =========================
@router.get("/")
def get_all_api(db: Session = Depends(get_db)):
    return success_response(get_all(db))


# =========================
# GET BY ID
# =========================
@router.get("/{id}")
def get_api(id: int, db: Session = Depends(get_db)):
    return success_response(get_by_id(db, id))


# =========================
# UPDATE
# =========================
@router.put("/{id}")
def update_api(id: int, payload: DepartmentUpdate, db: Session = Depends(get_db)):
    return success_response(update(db, id, payload), "Updated")


# =========================
# SOFT DELETE
# =========================
@router.delete("/{id}")
def delete_api(id: int, db: Session = Depends(get_db)):
    return success_response(
        soft_delete(db, id),
        "Department deactivated successfully"
    )