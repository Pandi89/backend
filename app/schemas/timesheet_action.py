from pydantic import BaseModel
from typing import List


class BulkApproveRequest(BaseModel):
    timesheet_ids: List[int]
    approver_id: int