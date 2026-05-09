from sqlalchemy.orm import Session
from app.db.models.role import Role
from app.core.exceptions import AppException


# =========================
# CREATE
# =========================
def create_role(db: Session, payload):
    existing = db.query(Role).filter(Role.name == payload.name).first()
    if existing:
        raise AppException("Role already exists")

    role = Role(**payload.dict())
    db.add(role)
    db.commit()
    db.refresh(role)

    return role


# =========================
# GET ALL
# =========================
def get_all_roles(db: Session):
    return db.query(Role).filter(Role.is_active == True).all()


# =========================
# GET BY ID
# =========================
def get_role_by_id(db: Session, role_id: int):
    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        raise AppException("Role not found")

    return role


# =========================
# UPDATE / SOFT DELETE
# =========================
def update_role(db: Session, role_id: int, payload):
    role = get_role_by_id(db, role_id)

    update_data = payload.dict(exclude_unset=True)

    for key, value in update_data.items():
        setattr(role, key, value)

    db.commit()
    db.refresh(role)

    return role