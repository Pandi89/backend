from pydantic import BaseModel

class CountryBase(BaseModel):
    name: str
    iso2: str | None = None
    phone_code: str | None = None
    currency: str | None = None
    region: str | None = None

class CountryCreate(CountryBase):
    pass

class CountryUpdate(CountryBase):
    is_active: bool | None = None

class CountryResponse(CountryBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True