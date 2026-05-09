from pydantic import BaseModel


class DesignationCreate(BaseModel):
    code: str
    name: str
    department_id: int | None = None
    created_by: int | None = None


class DesignationUpdate(BaseModel):
    name: str | None = None
    department_id: int | None = None
    is_active: bool | None = None
    updated_by: int | None = None