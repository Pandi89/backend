from pydantic import BaseModel
from typing import Optional


class ClientCreate(BaseModel):
    client_code: str
    client_name: str
    contact_person: str | None = None
    contact_email: str | None = None
    contact_phone: str | None = None
    address: str | None = None


class ClientUpdate(BaseModel):
    client_code: Optional[str] = None
    client_name: Optional[str] = None
    contact_person: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = None

    status: Optional[str] = None
    is_active: Optional[bool] = None

    created_by: Optional[int] = None
    updated_by: Optional[int] = None