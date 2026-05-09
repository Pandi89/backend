from pydantic import BaseModel

class BusinessUnitCreate(BaseModel):
    code: str
    name: str
    created_by: int | None = None


class BusinessUnitUpdate(BaseModel):
    name: str | None = None
    is_active: bool | None = None
    updated_by: int | None = None