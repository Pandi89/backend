from sqlalchemy.orm import Session
from app.db.models.business_unit import BusinessUnit
from app.core.exceptions import AppException


def create(db: Session, payload):
    if db.query(BusinessUnit).filter_by(code=payload.code).first():
        raise AppException("Already exists")

    obj = BusinessUnit(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_all(db: Session):
    return db.query(BusinessUnit).filter_by(is_active=True).all()


def get_by_id(db: Session, id: int):
    obj = db.query(BusinessUnit).filter_by(id=id).first()
    if not obj:
        raise AppException("Not found")
    return obj


def update(db: Session, id: int, payload):
    obj = get_by_id(db, id)

    for k, v in payload.dict(exclude_unset=True).items():
        setattr(obj, k, v)

    db.commit()
    db.refresh(obj)
    return obj


def soft_delete(db, id: int):
    obj = db.query(BusinessUnit).filter(BusinessUnit.id == id).first()

    if not obj:
        raise AppException("Business Unit not found")

    if not obj.is_active:
        raise AppException("Already inactive")

    obj.is_active = False

    db.commit()
    db.refresh(obj)

    return obj