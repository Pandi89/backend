from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.role_service import *
from app.schemas.role import *
from app.utils.serializer import serialize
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
def create_api(payload: RoleCreate, db: Session = Depends(get_db)):
    role = create_role(db, payload)
    return success_response(serialize(role), "Role created successfully")


# =========================
# GET ALL
# =========================
@router.get("/")
def get_all_api(db: Session = Depends(get_db)):
    roles = get_all_roles(db)
    return success_response([serialize(r) for r in roles])


# =========================
# GET BY ID
# =========================
@router.get("/{role_id}")
def get_api(role_id: int, db: Session = Depends(get_db)):
    role = get_role_by_id(db, role_id)
    return success_response(serialize(role))


# =========================
# UPDATE / SOFT DELETE
# =========================
@router.put("/{role_id}")
def update_api(role_id: int, payload: RoleUpdate, db: Session = Depends(get_db)):
    role = update_role(db, role_id, payload)
    return success_response(serialize(role), "Role updated successfully")