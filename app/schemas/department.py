from pydantic import BaseModel

class DepartmentCreate(BaseModel):
    code: str
    name: str
    business_unit_id: int | None = None


class DepartmentUpdate(BaseModel):
    name: str | None = None
    business_unit_id: int | None = None
    is_active: bool | None = None