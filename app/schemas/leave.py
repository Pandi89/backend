from pydantic import BaseModel
from datetime import date
from typing import Optional


class LeaveCreate(BaseModel):
    employee_id: int
    start_date: date
    end_date: date
    leave_type_id: int
    is_half_day: Optional[bool] = False
    half_day_type: Optional[str] = None  # FIRST_HALF / SECOND_HALF
    comments: str | None = None
    cc_emails: list[str] | None = None

class LeaveApprove(BaseModel):
    approver_id: int


class LeaveReject(BaseModel):
    rejected_by: int
    reason: str