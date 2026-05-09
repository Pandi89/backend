from pydantic import BaseModel
from datetime import date
from typing import Optional


class HolidayCalendarCreate(BaseModel):
    calendar_code: str
    year: int
    holiday_date: Optional[date] = None

    country_id: Optional[int] = None
    city_id: Optional[int] = None

    description: Optional[str] = None


class HolidayCalendarUpdate(BaseModel):
    year: Optional[int] = None
    holiday_date: Optional[date] = None

    country_id: Optional[int] = None
    city_id: Optional[int] = None

    description: Optional[str] = None
    is_active: Optional[bool] = None