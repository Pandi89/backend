from pydantic import BaseModel


class DocumentCreate(BaseModel):
    employee_id: int
    document_type: str
    document_number: str | None = None
    file_path: str | None = None


class DocumentUpdate(BaseModel):
    document_type: str | None = None
    document_number: str | None = None
    file_path: str | None = None
    is_active: bool | None = None