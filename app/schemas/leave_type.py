from pydantic import BaseModel


class LeaveTypeCreate(BaseModel):
    code: str
    name: str
    description: str | None = None
    max_per_year: float | None = None
    carry_forward: bool | None = False
    encashable: bool | None = False


class LeaveTypeUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    max_per_year: float | None = None
    carry_forward: bool | None = None
    encashable: bool | None = None
    is_active: bool | None = None