from pydantic import BaseModel
from typing import Optional

class CityBase(BaseModel):
    state_id: int
    name: str
    is_base_location: bool = False

class CityCreate(CityBase):
    pass

class CityUpdate(BaseModel):
    state_id: Optional[int] = None
    name: Optional[str] = None
    is_base_location: Optional[bool] = None
    is_active: Optional[bool] = None

class CityResponse(CityBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True