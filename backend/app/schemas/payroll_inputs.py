from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class PayrollInputBase(BaseModel):
    employee_id: str
    payroll_month: str = Field(pattern=r"^\d{4}-\d{2}$")
    x: float = 0
    ot: float = 0
    bonus: float = 0
    night: float = 0
    loan: float = 0
    late: float = 0
    holiday: float = 0
    rate: float = 1
    extra: float = 0
    note: str = ""


class PayrollInputCreate(PayrollInputBase):
    pass


class PayrollInputUpdate(BaseModel):
    employee_id: Optional[str] = None
    payroll_month: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}$")
    x: Optional[float] = None
    ot: Optional[float] = None
    bonus: Optional[float] = None
    night: Optional[float] = None
    loan: Optional[float] = None
    late: Optional[float] = None
    holiday: Optional[float] = None
    rate: Optional[float] = None
    extra: Optional[float] = None
    note: Optional[str] = None


class PayrollInputResponse(PayrollInputBase):
    id: int
    created_at: str
    updated_at: str

