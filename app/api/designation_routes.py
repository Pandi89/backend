from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.designation_service import *
from app.schemas.designation import *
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
def create_api(payload: DesignationCreate, db: Session = Depends(get_db)):
    obj = create_designation(db, payload)
    return success_response(obj, "Designation created")


# =========================
# GET ALL
# =========================
@router.get("/")
def get_all_api(db: Session = Depends(get_db)):
    return success_response(get_all_designations(db))


# =========================
# GET BY ID
# =========================
@router.get("/{id}")
def get_api(id: int, db: Session = Depends(get_db)):
    return success_response(get_designation_by_id(db, id))


# =========================
# UPDATE
# =========================
@router.put("/{id}")
def update_api(id: int, payload: DesignationUpdate, db: Session = Depends(get_db)):
    obj = update_designation(db, id, payload)
    return success_response(obj, "Updated successfully")


# =========================
# SOFT DELETE
# =========================
@router.delete("/{id}")
def delete_api(id: int, db: Session = Depends(get_db)):
    return success_response(
        soft_delete_designation(db, id),
        "Designation deactivated successfully"
    )