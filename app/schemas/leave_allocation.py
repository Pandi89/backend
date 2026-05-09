from pydantic import BaseModel


class LeaveAllocationCreate(BaseModel):
    employee_id: int
    leave_type_id: int
    year: int
    allocated_leaves: float = 0
    carry_forward_leaves: float = 0


class LeaveAllocationUpdate(BaseModel):
    allocated_leaves: float | None = None
    carry_forward_leaves: float | None = None
    used_leaves: float | None = None
    applied_leaves: float | None = None