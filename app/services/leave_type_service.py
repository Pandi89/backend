from sqlalchemy.orm import Session
from app.db.models.leave_type import LeaveType
from app.core.exceptions import AppException


def create(db: Session, payload):
    if db.query(LeaveType).filter_by(code=payload.code).first():
        raise AppException("Leave type exists")

    obj = LeaveType(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_all(db: Session):
    return db.query(LeaveType).filter_by(is_active=True).all()


def get_by_id(db: Session, id: int):
    obj = db.query(LeaveType).filter_by(id=id).first()
    if not obj:
        raise AppException("Not found")
    return obj


def update(db: Session, id: int, payload):
    obj = get_by_id(db, id)

    if not obj.is_active:
        raise AppException("Cannot update inactive leave type")

    for k, v in payload.dict(exclude_unset=True).items():
        setattr(obj, k, v)

    db.commit()
    db.refresh(obj)

    return obj


def soft_delete(db: Session, id: int):
    obj = db.query(LeaveType).filter(LeaveType.id == id).first()

    if not obj:
        raise AppException("Leave type not found")

    if not obj.is_active:
        raise AppException("Already inactive")

    obj.is_active = False

    db.commit()
    db.refresh(obj)

    return obj