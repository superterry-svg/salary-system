from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PayrollCalculation:
    payroll_input_id: int
    employee_id: str
    payroll_month: str
    formula_used: str
    input_snapshot: str
    result_amount: float

