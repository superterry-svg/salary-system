from __future__ import annotations

from pydantic import BaseModel


class PayrollResultResponse(BaseModel):
    id: int
    payroll_input_id: int
    employee_id: str
    payroll_month: str
    formula_used: str
    input_snapshot: str
    result_amount: float
    note: str
    created_at: str

