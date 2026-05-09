from pydantic import BaseModel
from datetime import date
from typing import Optional


class EmployeeProjectCreate(BaseModel):
    employee_id: int
    project_id: int
    assigned_date: date
    allocation_start_date: date
    allocation_end_date: Optional[date] = None
    expected_release_date: Optional[date] = None
    assigned_by: Optional[int] = None


class EmployeeProjectUpdate(BaseModel):
    allocation_end_date: Optional[date] = None
    expected_release_date: Optional[date] = None
    status: Optional[str] = None
    updated_by: Optional[int] = None


class EmployeeProjectResponse(BaseModel):
    id: int
    employee_id: int
    project_id: int
    status: str
    is_active: bool

    class Config:
        from_attributes = True


class EmployeeProjectFilter(BaseModel):
    employee_id: Optional[int] = None
    project_id: Optional[int] = None

    assigned_date: Optional[date] = None
    allocation_start_date: Optional[date] = None
    allocation_end_date: Optional[date] = None

    expected_release_date: Optional[date] = None
    actual_release_date: Optional[date] = None

    status: Optional[str] = None