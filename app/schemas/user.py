from pydantic import BaseModel

class UserUpdate(BaseModel):
    email: str | None = None
    password: str | None = None
    role_id: int | None = None

    is_active: bool | None = None
    is_project_manager: bool | None = None
    is_reporting_manager: bool | None = None