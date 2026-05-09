from sqlalchemy.orm import Session
from app.db.models.holiday_calendar import HolidayCalendar
from app.db.models.country import Country
from app.db.models.city import City
from app.core.exceptions import AppException


def create(db: Session, payload):
    obj = HolidayCalendar(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def _format_response(obj, country_name=None, city_name=None):
    return {
        "id": obj.id,
        "calendar_code": obj.calendar_code,
        "year": obj.year,
        "holiday_date": obj.holiday_date,
        "country_id": obj.country_id,
        "country_name": country_name,
        "city_id": obj.city_id,
        "city_name": city_name,
        "description": obj.description,
        "is_active": obj.is_active,
        "created_at": obj.created_at,
        "updated_at": obj.updated_at
    }


def get_all(db: Session):
    records = (
        db.query(HolidayCalendar, Country.name, City.name)
        .outerjoin(Country, Country.id == HolidayCalendar.country_id)
        .outerjoin(City, City.id == HolidayCalendar.city_id)
        .filter(HolidayCalendar.is_active == True)
        .all()
    )

    result = []
    for obj, country_name, city_name in records:
        result.append(_format_response(obj, country_name, city_name))

    return result


def get_by_id(db: Session, id: int):
    record = (
        db.query(HolidayCalendar, Country.name, City.name)
        .outerjoin(Country, Country.id == HolidayCalendar.country_id)
        .outerjoin(City, City.id == HolidayCalendar.city_id)
        .filter(HolidayCalendar.id == id)
        .first()
    )

    if not record:
        raise AppException("Not found")

    obj, country_name, city_name = record
    return _format_response(obj, country_name, city_name)


def update(db: Session, id: int, payload):
    obj = db.query(HolidayCalendar).filter_by(id=id).first()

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
    obj = db.query(HolidayCalendar).filter_by(id=id).first()

    if not obj:
        raise AppException("Not found")

    obj.is_active = False

    db.commit()
    db.refresh(obj)

    return obj


def get_filtered(db: Session, country_id=None, city_id=None, year=None):
    query = (
        db.query(HolidayCalendar, Country.name, City.name)
        .outerjoin(Country, Country.id == HolidayCalendar.country_id)
        .outerjoin(City, City.id == HolidayCalendar.city_id)
        .filter(HolidayCalendar.is_active == True)
    )

    # Apply filters dynamically
    if country_id:
        query = query.filter(HolidayCalendar.country_id == country_id)

    if city_id:
        query = query.filter(HolidayCalendar.city_id == city_id)

    if year:
        query = query.filter(HolidayCalendar.year == year)

    records = query.all()

    result = []
    for obj, country_name, city_name in records:
        result.append({
            "id": obj.id,
            "calendar_code": obj.calendar_code,
            "year": obj.year,
            "holiday_date": obj.holiday_date,
            "country_id": obj.country_id,
            "country_name": country_name,
            "city_id": obj.city_id,
            "city_name": city_name,
            "description": obj.description,
            "is_active": obj.is_active
        })

    return result