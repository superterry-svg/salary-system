from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class EmployeeBase(BaseModel):
    chinese_name: str
    english_name: str = ""
    job_type: str = ""
    base_salary: float = 0
    template_id: Optional[str] = None
    custom_formula: str = ""
    rate_type: str = ""
    hire_date: str = ""
    status: str = Field(default="Active", pattern="^(Active|Inactive)$")
    note: str = ""


class EmployeeCreate(EmployeeBase):
    id: str


class EmployeeUpdate(BaseModel):
    chinese_name: Optional[str] = None
    english_name: Optional[str] = None
    job_type: Optional[str] = None
    base_salary: Optional[float] = None
    template_id: Optional[str] = None
    custom_formula: Optional[str] = None
    rate_type: Optional[str] = None
    hire_date: Optional[str] = None
    status: Optional[str] = Field(default=None, pattern="^(Active|Inactive)$")
    note: Optional[str] = None


class EmployeeResponse(EmployeeCreate):
    created_at: str
    updated_at: str

