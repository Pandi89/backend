from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.document_service import *
from app.schemas.document import *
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
def create_api(payload: DocumentCreate, db: Session = Depends(get_db)):
    return success_response(create_document(db, payload), "Document created")


# =========================
# GET ALL
# =========================
@router.get("/")
def get_all_api(db: Session = Depends(get_db)):
    return success_response(get_all_documents(db))


# =========================
# GET BY ID
# =========================
@router.get("/{id}")
def get_api(id: int, db: Session = Depends(get_db)):
    return success_response(get_document_by_id(db, id))


# =========================
# UPDATE
# =========================
@router.put("/{id}")
def update_api(id: int, payload: DocumentUpdate, db: Session = Depends(get_db)):
    return success_response(update_document(db, id, payload), "Updated successfully")


# =========================
# SOFT DELETE
# =========================
@router.delete("/{id}")
def delete_api(id: int, db: Session = Depends(get_db)):
    return success_response(
        soft_delete_document(db, id),
        "Document deleted (soft) successfully"
    )