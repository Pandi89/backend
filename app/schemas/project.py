from pydantic import BaseModel
from datetime import date
from typing import Optional


class ProjectCreate(BaseModel):
    project_code: str
    project_name: str
    description: Optional[str] = None

    client_id: int
    project_manager: Optional[int] = None

    start_date: date
    end_date: Optional[date] = None

    status: Optional[str] = "PLANNED"

    budget_amount: Optional[float] = None
    currency: Optional[str] = "INR"

    is_active: Optional[bool] = True


class ProjectUpdate(BaseModel):
    project_name: Optional[str] = None
    description: Optional[str] = None

    client_id: Optional[int] = None
    project_manager: Optional[int] = None

    status: Optional[str] = None
    budget_amount: Optional[float] = None
    currency: Optional[str] = None

    end_date: Optional[date] = None
    is_active: Optional[bool] = None


class ProjectFilter(BaseModel):
    project_code: Optional[str] = None
    project_name: Optional[str] = None
    client_id: Optional[int] = None
    project_manager: Optional[int] = None

    status: Optional[str] = None
    is_active: Optional[bool] = None

    start_date_from: Optional[date] = None
    start_date_to: Optional[date] = None

    end_date_from: Optional[date] = None
    end_date_to: Optional[date] = None

    min_budget: Optional[float] = None
    max_budget: Optional[float] = None

    currency: Optional[str] = None