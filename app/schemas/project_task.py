from pydantic import BaseModel
from typing import Optional


class ProjectTaskCreate(BaseModel):
    project_id: int
    task_name: str
    description: Optional[str] = None
    created_by: Optional[int] = None


class ProjectTaskUpdate(BaseModel):
    task_name: Optional[str] = None
    description: Optional[str] = None
    updated_by: Optional[int] = None
    is_active: Optional[bool] = None


class ProjectTaskResponse(BaseModel):
    id: int
    project_id: int
    task_name: str
    is_active: bool

    class Config:
        from_attributes = True