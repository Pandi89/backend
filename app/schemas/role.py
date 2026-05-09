from pydantic import BaseModel


class RoleCreate(BaseModel):
    name: str
    description: str | None = None
    created_by: int | None = None


class RoleUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None
    updated_by: int | None = None