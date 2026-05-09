from sqlalchemy.orm import Session
from app.db.models.department import Department
from app.db.models.business_unit import BusinessUnit
from app.core.exceptions import AppException


# =========================
# CREATE
# =========================
def create(db: Session, payload):
    if db.query(Department).filter_by(code=payload.code).first():
        raise AppException("Department already exists")

    obj = Department(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)

    return obj


# =========================
# GET ALL (WITH BU NAME)
# =========================
def get_all(db: Session):
    results = db.query(Department, BusinessUnit)\
        .outerjoin(BusinessUnit, Department.business_unit_id == BusinessUnit.id)\
        .filter(Department.is_active == True)\
        .all()

    data = []

    for dept, bu in results:
        data.append({
            "id": dept.id,
            "code": dept.code,
            "name": dept.name,

            "business_unit_id": dept.business_unit_id,
            "business_unit_name": bu.name if bu else None,

            "is_active": dept.is_active,
            "created_at": dept.created_at
        })

    return data


# =========================
# GET BY ID (WITH BU NAME)
# =========================
def get_by_id(db: Session, id: int):
    result = db.query(Department, BusinessUnit)\
        .outerjoin(BusinessUnit, Department.business_unit_id == BusinessUnit.id)\
        .filter(Department.id == id)\
        .first()

    if not result:
        raise AppException("Department not found")

    dept, bu = result

    return {
        "id": dept.id,
        "code": dept.code,
        "name": dept.name,

        "business_unit_id": dept.business_unit_id,
        "business_unit_name": bu.name if bu else None,

        "is_active": dept.is_active,
        "created_at": dept.created_at
    }


# =========================
# UPDATE
# =========================
def update(db: Session, id: int, payload):
    obj = db.query(Department).filter(Department.id == id).first()

    if not obj:
        raise AppException("Department not found")

    if not obj.is_active:
        raise AppException("Cannot update inactive record")

    for k, v in payload.dict(exclude_unset=True).items():
        setattr(obj, k, v)

    db.commit()
    db.refresh(obj)

    return obj


# =========================
# SOFT DELETE
# =========================
def soft_delete(db: Session, id: int):
    obj = db.query(Department).filter(Department.id == id).first()

    if not obj:
        raise AppException("Department not found")

    if not obj.is_active:
        raise AppException("Already inactive")

    obj.is_active = False

    db.commit()
    db.refresh(obj)

    return obj