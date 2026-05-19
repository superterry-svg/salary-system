from __future__ import annotations

from io import BytesIO
from typing import Any

import openpyxl
from openpyxl.styles import Font

from backend.app.services.errors import NotFoundError, ValidationError


PAYROLL_IMPORT_HEADERS = [
    "employee_id",
    "payroll_month",
    "x",
    "ot",
    "bonus",
    "night",
    "loan",
    "late",
    "holiday",
    "rate",
    "extra",
    "note",
]

PAYROLL_EXPORT_HEADERS = [
    "employee_id",
    "chinese_name",
    "payroll_month",
    "x",
    "ot",
    "bonus",
    "night",
    "loan",
    "late",
    "holiday",
    "rate",
    "extra",
    "result_amount",
    "formula_used",
    "note",
]

EMPLOYEE_EXPORT_HEADERS = [
    "id",
    "chinese_name",
    "english_name",
    "job_type",
    "base_salary",
    "template_id",
    "custom_formula",
    "rate_type",
    "hire_date",
    "status",
    "note",
]


def export_payroll_month(connection, payroll_month: str) -> bytes:
    rows = connection.execute(
        """
        SELECT
            i.employee_id,
            e.chinese_name,
            i.payroll_month,
            i.x,
            i.ot,
            i.bonus,
            i.night,
            i.loan,
            i.late,
            i.holiday,
            i.rate,
            i.extra,
            r.result_amount,
            r.formula_used,
            i.note
        FROM payroll_inputs i
        JOIN employees e ON e.id = i.employee_id
        LEFT JOIN payroll_results r ON r.payroll_input_id = i.id
        WHERE i.payroll_month = ?
        ORDER BY i.employee_id
        """,
        (payroll_month,),
    ).fetchall()

    return _build_workbook("Payroll", PAYROLL_EXPORT_HEADERS, [dict(row) for row in rows])


def export_employees(connection, employee_id: str | None = None) -> bytes:
    if employee_id:
        rows = connection.execute(
            "SELECT * FROM employees WHERE id = ? ORDER BY id",
            (employee_id,),
        ).fetchall()
        if not rows:
            raise NotFoundError("Employee not found")
    else:
        rows = connection.execute("SELECT * FROM employees ORDER BY id").fetchall()

    return _build_workbook("Employees", EMPLOYEE_EXPORT_HEADERS, [dict(row) for row in rows])


def import_payroll_inputs(connection, content: bytes, confirm: bool = False) -> dict[str, Any]:
    try:
        workbook = openpyxl.load_workbook(BytesIO(content), data_only=True)
    except Exception as exc:
        raise ValidationError("Invalid Excel file") from exc

    sheet = workbook.active
    headers = [str(cell.value or "").strip() for cell in sheet[1]]
    missing_headers = [header for header in PAYROLL_IMPORT_HEADERS if header not in headers]
    if missing_headers:
        raise ValidationError(f"Missing columns: {', '.join(missing_headers)}")

    imported_count = 0
    updated_count = 0
    errors: list[dict[str, Any]] = []

    for row_index in range(2, sheet.max_row + 1):
        values = {
            header: sheet.cell(row=row_index, column=headers.index(header) + 1).value
            for header in PAYROLL_IMPORT_HEADERS
        }
        if _is_empty_row(values):
            continue

        try:
            payload = _normalize_payroll_row(connection, values)
            existing = connection.execute(
                """
                SELECT id FROM payroll_inputs
                WHERE employee_id = ? AND payroll_month = ?
                """,
                (payload["employee_id"], payload["payroll_month"]),
            ).fetchone()

            if existing and not confirm:
                raise ValidationError("Payroll input already exists")

            if existing:
                _update_payroll_input(connection, existing["id"], payload)
                updated_count += 1
            else:
                _insert_payroll_input(connection, payload)
                imported_count += 1
        except Exception as exc:
            errors.append({"row": row_index, "message": str(exc)})

    connection.commit()
    return {
        "imported_count": imported_count,
        "updated_count": updated_count,
        "errors": errors,
    }


def _build_workbook(sheet_name: str, headers: list[str], rows: list[dict[str, Any]]) -> bytes:
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = sheet_name
    sheet.append(headers)

    for cell in sheet[1]:
        cell.font = Font(bold=True)

    for row in rows:
        sheet.append([row.get(header, "") for header in headers])

    _auto_width(sheet)

    output = BytesIO()
    workbook.save(output)
    return output.getvalue()


def _auto_width(sheet) -> None:
    for column_cells in sheet.columns:
        max_length = 0
        column_letter = column_cells[0].column_letter
        for cell in column_cells:
            value = "" if cell.value is None else str(cell.value)
            max_length = max(max_length, len(value))
        sheet.column_dimensions[column_letter].width = min(max(max_length + 2, 10), 40)


def _is_empty_row(values: dict[str, Any]) -> bool:
    return all(value is None or str(value).strip() == "" for value in values.values())


def _normalize_payroll_row(connection, values: dict[str, Any]) -> dict[str, Any]:
    employee_id = str(values["employee_id"] or "").strip()
    payroll_month = str(values["payroll_month"] or "").strip()
    if not employee_id:
        raise ValidationError("employee_id is required")
    if not payroll_month:
        raise ValidationError("payroll_month is required")

    employee = connection.execute(
        "SELECT id FROM employees WHERE id = ?",
        (employee_id,),
    ).fetchone()
    if employee is None:
        raise ValidationError("Employee not found")

    payload = {
        "employee_id": employee_id,
        "payroll_month": payroll_month,
        "note": str(values.get("note") or ""),
    }
    for field in PAYROLL_IMPORT_HEADERS:
        if field in {"employee_id", "payroll_month", "note"}:
            continue
        payload[field] = float(values.get(field) or 0)
    if payload["rate"] == 0:
        payload["rate"] = 1
    return payload


def _insert_payroll_input(connection, payload: dict[str, Any]) -> None:
    fields = PAYROLL_IMPORT_HEADERS
    placeholders = ", ".join("?" for _ in fields)
    connection.execute(
        f"INSERT INTO payroll_inputs ({', '.join(fields)}) VALUES ({placeholders})",
        [payload[field] for field in fields],
    )


def _update_payroll_input(connection, payroll_input_id: int, payload: dict[str, Any]) -> None:
    fields = [field for field in PAYROLL_IMPORT_HEADERS if field not in {"employee_id", "payroll_month"}]
    assignments = ", ".join(f"{field} = ?" for field in fields)
    connection.execute(
        f"UPDATE payroll_inputs SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        [payload[field] for field in fields] + [payroll_input_id],
    )

