from sqlalchemy.orm import Session
from app.db.models.weekend_config import WeekendConfig
from app.db.models.country import Country
from app.db.models.city import City
from app.core.exceptions import AppException

DAY_MAP = {
    0: "Sunday",
    1: "Monday",
    2: "Tuesday",
    3: "Wednesday",
    4: "Thursday",
    5: "Friday",
    6: "Saturday"
}

def create(db: Session, payload):
    obj = WeekendConfig(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_all(db: Session):
    return db.query(WeekendConfig).filter(WeekendConfig.is_active == True).all()


def get_by_id(db: Session, id: int):
    record = (
        db.query(WeekendConfig, Country.name, City.name)
        .outerjoin(Country, Country.id == WeekendConfig.country_id)
        .outerjoin(City, City.id == WeekendConfig.location_id)
        .filter(WeekendConfig.id == id)
        .first()
    )

    if not record:
        raise AppException("Not found")

    obj, country_name, city_name = record

    return {
        "id": obj.id,
        "country_id": obj.country_id,
        "country_name": country_name,

        "location_id": obj.location_id,
        "location_name": city_name,

        "year": obj.year,
        "day_of_week": obj.day_of_week,
        "day_of_week_name": DAY_MAP.get(obj.day_of_week),

        "is_active": obj.is_active,
        "created_by": obj.created_by,
        "updated_by": obj.updated_by,
        "created_at": obj.created_at,
        "updated_at": obj.updated_at
    }

def update(db: Session, id: int, payload):
    obj = db.query(WeekendConfig).filter(WeekendConfig.id == id).first()

    if not obj:
        raise AppException("Not found")

    if not obj.is_active:
        raise AppException("Cannot update inactive record")

    for k, v in payload.dict(exclude_unset=True).items():
        setattr(obj, k, v)

    db.commit()
    db.refresh(obj)

    return obj


def soft_delete(db: Session, id: int):
    obj = db.query(WeekendConfig).filter(WeekendConfig.id == id).first()

    if not obj:
        raise AppException("Not found")

    obj.is_active = False
    db.commit()
    db.refresh(obj)

    return obj


# 🔥 FILTER API
def get_by_filter(db, country_id=None, location_id=None, year=None):
    query = (
        db.query(WeekendConfig, Country.name, City.name)
        .outerjoin(Country, Country.id == WeekendConfig.country_id)
        .outerjoin(City, City.id == WeekendConfig.location_id)
        .filter(WeekendConfig.is_active == True)
    )

    if country_id:
        query = query.filter(WeekendConfig.country_id == country_id)

    if location_id:
        query = query.filter(WeekendConfig.location_id == location_id)

    if year:
        query = query.filter(WeekendConfig.year == year)

    records = query.all()

    result = []
    for obj, country_name, city_name in records:
        result.append({
            "id": obj.id,
            "country_id": obj.country_id,
            "country_name": country_name,

            "location_id": obj.location_id,
            "location_name": city_name,

            "year": obj.year,
            "day_of_week": obj.day_of_week,
            "day_of_week_name": DAY_MAP.get(obj.day_of_week),

            "is_active": obj.is_active,
            "created_by": obj.created_by,
            "updated_by": obj.updated_by,
            "created_at": obj.created_at,
            "updated_at": obj.updated_at
        })

    return result