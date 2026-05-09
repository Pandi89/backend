from sqlalchemy.orm import Session
from app.db.models.country import Country

def create_country(db: Session, data):
    obj = Country(**data.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def get_all_countries(db: Session):
    return db.query(Country).filter(Country.is_active == True).all()

def get_country(db: Session, id: int):
    return db.query(Country).filter(Country.id == id).first()

def update_country(db: Session, id: int, data):
    obj = db.query(Country).filter(Country.id == id).first()
    for key, value in data.dict(exclude_unset=True).items():
        setattr(obj, key, value)
    db.commit()
    return obj

def soft_delete_country(db: Session, id: int):
    obj = db.query(Country).filter(Country.id == id).first()
    obj.is_active = False
    db.commit()
    return obj