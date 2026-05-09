from pydantic import BaseModel
from typing import List, Optional
from datetime import date


class TimesheetDay(BaseModel):
    work_date: date
    hours: float = 0
    remarks: Optional[str] = None


class TimesheetRow(BaseModel):
    project_id: int
    task_id: int
    days: List[TimesheetDay]


class TimesheetSaveRequest(BaseModel):
    timesheet_id: int
    rows: List[TimesheetRow]


class TimesheetSubmit(BaseModel):
    timesheet_id: int


class TimesheetApprove(BaseModel):
    approver_id: int


class TimesheetReject(BaseModel):
    rejected_by: int
    reason: str