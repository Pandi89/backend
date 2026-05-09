from pydantic import BaseModel
from typing import Optional


class WeekendConfigCreate(BaseModel):
    country_id: int
    location_id: int
    year: int
    day_of_week: int


class WeekendConfigUpdate(BaseModel):
    country_id: Optional[int] = None
    location_id: Optional[int] = None
    year: Optional[int] = None
    day_of_week: Optional[int] = None
    is_active: Optional[bool] = None