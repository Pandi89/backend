from sqlalchemy import Column, BigInteger, String, Integer, Boolean, Text, TIMESTAMP, Date
from sqlalchemy.sql import func
from app.db.base import Base


class HolidayCalendar(Base):
    __tablename__ = "holiday_calendars"

    id = Column(BigInteger, primary_key=True, index=True)

    calendar_code = Column(String(30), nullable=False)
    year = Column(Integer, nullable=False)

    country_id = Column(BigInteger)
    city_id = Column(BigInteger)

    description = Column(Text)
    holiday_date = Column(Date)

    is_active = Column(Boolean, default=True)

    created_by = Column(BigInteger)
    updated_by = Column(BigInteger)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())