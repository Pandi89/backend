from sqlalchemy.orm import Session
from app.db.models.city import City
from app.db.models.state import State

# Create City
def create_city(db: Session, data):
    # Validate state exists
    state = db.query(State).filter(State.id == data.state_id).first()
    if not state:
        raise Exception("State not found")

    obj = City(**data.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# Get All Cities
def get_all_cities(db: Session):
    return db.query(City).filter(City.is_active == True).all()


# Get City by ID
def get_city(db: Session, id: int):
    return db.query(City).filter(City.id == id).first()


# Update City
def update_city(db: Session, id: int, data):
    obj = db.query(City).filter(City.id == id).first()
    if not obj:
        raise Exception("City not found")

    # Optional: validate state change
    if data.state_id:
        state = db.query(State).filter(State.id == data.state_id).first()
        if not state:
            raise Exception("State not found")

    for key, value in data.dict(exclude_unset=True).items():
        setattr(obj, key, value)

    db.commit()
    db.refresh(obj)
    return obj


# Soft Delete
def soft_delete_city(db: Session, id: int):
    obj = db.query(City).filter(City.id == id).first()
    if not obj:
        raise Exception("City not found")

    obj.is_active = False
    db.commit()
    return obj


def get_base_locations(db: Session):
    return db.query(City).filter(
        City.is_active == True,
        City.is_base_location == True
    ).all()