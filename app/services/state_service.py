from sqlalchemy.orm import Session
from app.db.models.state import State
from app.db.models.country import Country

# Create State
def create_state(db: Session, data):
    # Validate country exists
    country = db.query(Country).filter(Country.id == data.country_id).first()
    if not country:
        raise Exception("Country not found")

    obj = State(**data.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# Get All States (only active)
def get_all_states(db: Session):
    return db.query(State).filter(State.is_active == True).all()


# Get State by ID
def get_state(db: Session, id: int):
    return db.query(State).filter(State.id == id).first()


# Update State
def update_state(db: Session, id: int, data):
    obj = db.query(State).filter(State.id == id).first()
    if not obj:
        raise Exception("State not found")

    # Optional: validate country change
    if data.country_id:
        country = db.query(Country).filter(Country.id == data.country_id).first()
        if not country:
            raise Exception("Country not found")

    for key, value in data.dict(exclude_unset=True).items():
        setattr(obj, key, value)

    db.commit()
    db.refresh(obj)
    return obj


# Soft Delete
def soft_delete_state(db: Session, id: int):
    obj = db.query(State).filter(State.id == id).first()
    if not obj:
        raise Exception("State not found")

    obj.is_active = False
    db.commit()
    return obj