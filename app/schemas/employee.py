from pydantic import BaseModel, EmailStr, field_validator
from datetime import date
from typing import Optional


class EmployeeBase(BaseModel):
    employee_code: str
    first_name: str
    last_name: str | None = None
    gender: str | None = None
    date_of_birth: date | None = None
    blood_group: str | None = None

    email: EmailStr
    phone_number: str
    emergency_contact: str | None = None
    emergency_contact_number: str | None = None

    department_id: int | None = None
    designation_id: int | None = None
    business_unit_id: int | None = None
    base_location_id: int | None = None
    manager_id: int | None = None

    employment_type: str | None = None
    employment_status: str | None = "ACTIVE"

    date_of_joining: date
    date_of_exit: date | None = None

    pan_number: str | None = None
    aadhar_number: str

    address_line1: str | None = None
    address_line2: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    postal_code: str | None = None

    created_by: int | None = None
    updated_by: int | None = None
    is_timesheet: bool | None = None


    @field_validator("date_of_birth")
    def validate_dob(cls, v):
        if v and v > date.today():
            raise ValueError("Date of birth cannot be future")
        return v

    @field_validator("date_of_exit")
    def validate_exit(cls, v, info):
        doj = info.data.get("date_of_joining")
        if v and doj and v < doj:
            raise ValueError("Date of exit cannot be before joining")
        return v


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    employee_code: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    blood_group: Optional[str] = None

    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    emergency_contact: Optional[str] = None
    emergency_contact_number: Optional[str] = None

    department_id: Optional[int] = None
    designation_id: Optional[int] = None
    business_unit_id: Optional[int] = None
    base_location_id: int | None = None
    manager_id: Optional[int] = None

    employment_type: Optional[str] = None
    employment_status: Optional[str] = None

    date_of_joining: Optional[date] = None
    date_of_exit: Optional[date] = None

    pan_number: Optional[str] = None
    aadhar_number: Optional[str] = None

    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    is_timesheet: bool | None = None

    updated_by: Optional[int] = None


EmployeeBase.model_rebuild()
EmployeeCreate.model_rebuild()
EmployeeUpdate.model_rebuild()