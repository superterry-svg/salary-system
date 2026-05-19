from __future__ import annotations

import json
import sqlite3
from decimal import Decimal
from typing import Any

from backend.app.formula import FormulaError, calculate_formula
from backend.app.models.payroll import PayrollCalculation
from backend.app.services.errors import NotFoundError, ValidationError
from backend.app.services.payroll_inputs import get_payroll_input


def calculate_payroll(
    connection: sqlite3.Connection,
    payroll_input_id: int,
) -> dict[str, Any]:
    payroll_input = get_payroll_input(connection, payroll_input_id)
    employee = _get_employee(connection, payroll_input["employee_id"])
    formula = _resolve_formula(connection, employee)
    variables = _build_variables(employee, payroll_input)

    try:
        result_amount = calculate_formula(formula, variables)
    except FormulaError as exc:
        raise ValidationError(str(exc)) from exc

    calculation = PayrollCalculation(
        payroll_input_id=payroll_input["id"],
        employee_id=payroll_input["employee_id"],
        payroll_month=payroll_input["payroll_month"],
        formula_used=formula,
        input_snapshot=json.dumps(variables, ensure_ascii=False, sort_keys=True),
        result_amount=float(result_amount),
    )

    # 重新計算時覆蓋同一筆 payroll_input 對應的結果，保留新的公式與輸入 snapshot。
    connection.execute(
        """
        INSERT INTO payroll_results (
            payroll_input_id,
            employee_id,
            payroll_month,
            formula_used,
            input_snapshot,
            result_amount
        )
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(payroll_input_id) DO UPDATE SET
            employee_id = excluded.employee_id,
            payroll_month = excluded.payroll_month,
            formula_used = excluded.formula_used,
            input_snapshot = excluded.input_snapshot,
            result_amount = excluded.result_amount,
            created_at = CURRENT_TIMESTAMP
        """,
        (
            calculation.payroll_input_id,
            calculation.employee_id,
            calculation.payroll_month,
            calculation.formula_used,
            calculation.input_snapshot,
            calculation.result_amount,
        ),
    )
    connection.commit()

    return get_payroll_result_by_input(connection, payroll_input_id)


def list_payroll_results(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = connection.execute(
        "SELECT * FROM payroll_results ORDER BY payroll_month DESC, employee_id"
    ).fetchall()
    return [dict(row) for row in rows]


def get_payroll_result(connection: sqlite3.Connection, result_id: int) -> dict[str, Any]:
    row = connection.execute(
        "SELECT * FROM payroll_results WHERE id = ?",
        (result_id,),
    ).fetchone()
    if row is None:
        raise NotFoundError("Payroll result not found")
    return dict(row)


def get_payroll_result_by_input(
    connection: sqlite3.Connection,
    payroll_input_id: int,
) -> dict[str, Any]:
    row = connection.execute(
        "SELECT * FROM payroll_results WHERE payroll_input_id = ?",
        (payroll_input_id,),
    ).fetchone()
    if row is None:
        raise NotFoundError("Payroll result not found")
    return dict(row)


def _get_employee(connection: sqlite3.Connection, employee_id: str) -> dict[str, Any]:
    row = connection.execute(
        "SELECT * FROM employees WHERE id = ?",
        (employee_id,),
    ).fetchone()
    if row is None:
        raise NotFoundError("Employee not found")
    return dict(row)


def _resolve_formula(connection: sqlite3.Connection, employee: dict[str, Any]) -> str:
    custom_formula = str(employee.get("custom_formula") or "").strip()
    if custom_formula:
        return custom_formula

    template_id = employee.get("template_id")
    if not template_id:
        raise ValidationError("Employee has no formula")

    row = connection.execute(
        "SELECT formula FROM salary_templates WHERE id = ?",
        (template_id,),
    ).fetchone()
    if row is None:
        raise ValidationError("Employee template not found")
    return str(row["formula"])


def _build_variables(
    employee: dict[str, Any],
    payroll_input: dict[str, Any],
) -> dict[str, str]:
    # 用字串保存 Decimal 來源，避免 JSON snapshot 出現浮點誤差。
    values = {
        "X": payroll_input["x"],
        "BASE": employee["base_salary"],
        "OT": payroll_input["ot"],
        "BONUS": payroll_input["bonus"],
        "NIGHT": payroll_input["night"],
        "LOAN": payroll_input["loan"],
        "LATE": payroll_input["late"],
        "HOLIDAY": payroll_input["holiday"],
        "RATE": payroll_input["rate"],
        "EXTRA": payroll_input["extra"],
    }
    return {key: str(Decimal(str(value))) for key, value in values.items()}

