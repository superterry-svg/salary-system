from __future__ import annotations

import sqlite3
from typing import Any

from backend.app.services.errors import ConflictError, NotFoundError


PAYROLL_INPUT_FIELDS = {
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
}


def create_payroll_input(connection: sqlite3.Connection, data: dict[str, Any]) -> dict[str, Any]:
    fields = [field for field in PAYROLL_INPUT_FIELDS if field in data]
    placeholders = ", ".join("?" for _ in fields)
    columns = ", ".join(fields)
    values = [data[field] for field in fields]

    try:
        cursor = connection.execute(
            f"INSERT INTO payroll_inputs ({columns}) VALUES ({placeholders})",
            values,
        )
        connection.commit()
    except sqlite3.IntegrityError as exc:
        raise ConflictError("Payroll input already exists or employee is invalid") from exc

    return get_payroll_input(connection, cursor.lastrowid)


def list_payroll_inputs(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = connection.execute(
        "SELECT * FROM payroll_inputs ORDER BY payroll_month DESC, employee_id"
    ).fetchall()
    return [dict(row) for row in rows]


def get_payroll_input(connection: sqlite3.Connection, payroll_input_id: int) -> dict[str, Any]:
    row = connection.execute(
        "SELECT * FROM payroll_inputs WHERE id = ?",
        (payroll_input_id,),
    ).fetchone()
    if row is None:
        raise NotFoundError("Payroll input not found")
    return dict(row)


def update_payroll_input(
    connection: sqlite3.Connection,
    payroll_input_id: int,
    data: dict[str, Any],
) -> dict[str, Any]:
    fields = [field for field in PAYROLL_INPUT_FIELDS if field in data]
    if not fields:
        return get_payroll_input(connection, payroll_input_id)

    assignments = ", ".join(f"{field} = ?" for field in fields)
    values = [data[field] for field in fields]
    values.append(payroll_input_id)

    try:
        cursor = connection.execute(
            f"UPDATE payroll_inputs SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            values,
        )
        connection.commit()
    except sqlite3.IntegrityError as exc:
        raise ConflictError("Payroll input update conflicts with existing data") from exc

    if cursor.rowcount == 0:
        raise NotFoundError("Payroll input not found")
    return get_payroll_input(connection, payroll_input_id)


def delete_payroll_input(connection: sqlite3.Connection, payroll_input_id: int) -> None:
    cursor = connection.execute(
        "DELETE FROM payroll_inputs WHERE id = ?",
        (payroll_input_id,),
    )
    connection.commit()
    if cursor.rowcount == 0:
        raise NotFoundError("Payroll input not found")

