from sqlalchemy.orm import Session
from app.db.models.designation import Designation
from app.db.models.department import Department
from app.core.exceptions import AppException


# =========================
# CREATE
# =========================
def create_designation(db: Session, payload):
    existing = db.query(Designation).filter_by(code=payload.code).first()
    if existing:
        raise AppException("Designation already exists")

    obj = Designation(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# =========================
# GET ALL (WITH DEPT NAME)
# =========================
def get_all_designations(db: Session):
    results = db.query(Designation, Department)\
        .outerjoin(Department, Designation.department_id == Department.id)\
        .filter(Designation.is_active == True)\
        .all()

    data = []

    for des, dept in results:
        data.append({
            "id": des.id,
            "code": des.code,
            "name": des.name,

            "department_id": des.department_id,
            "department_name": dept.name if dept else None,

            "is_active": des.is_active,
            "created_at": des.created_at
        })

    return data


# =========================
# GET BY ID (WITH DEPT NAME)
# =========================
def get_designation_by_id(db: Session, id: int):
    result = db.query(Designation, Department)\
        .outerjoin(Department, Designation.department_id == Department.id)\
        .filter(Designation.id == id)\
        .first()

    if not result:
        raise AppException("Designation not found")

    des, dept = result

    return {
        "id": des.id,
        "code": des.code,
        "name": des.name,

        "department_id": des.department_id,
        "department_name": dept.name if dept else None,

        "is_active": des.is_active,
        "created_at": des.created_at
    }


# =========================
# UPDATE
# =========================
def update_designation(db: Session, id: int, payload):
    obj = db.query(Designation).filter(Designation.id == id).first()

    if not obj:
        raise AppException("Designation not found")

    if not obj.is_active:
        raise AppException("Cannot update inactive record")

    for key, value in payload.dict(exclude_unset=True).items():
        setattr(obj, key, value)

    db.commit()
    db.refresh(obj)
    return obj


# =========================
# SOFT DELETE
# =========================
def soft_delete_designation(db: Session, id: int):
    obj = db.query(Designation).filter(Designation.id == id).first()

    if not obj:
        raise AppException("Designation not found")

    if not obj.is_active:
        raise AppException("Already inactive")

    obj.is_active = False

    db.commit()
    db.refresh(obj)

    return obj