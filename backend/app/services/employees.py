from __future__ import annotations

import sqlite3
from typing import Any

from backend.app.services.errors import ConflictError, NotFoundError


EMPLOYEE_FIELDS = {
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
}


def create_employee(connection: sqlite3.Connection, data: dict[str, Any]) -> dict[str, Any]:
    fields = [field for field in EMPLOYEE_FIELDS if field in data]
    placeholders = ", ".join("?" for _ in fields)
    columns = ", ".join(fields)
    values = [data[field] for field in fields]

    try:
        connection.execute(
            f"INSERT INTO employees ({columns}) VALUES ({placeholders})",
            values,
        )
        connection.commit()
    except sqlite3.IntegrityError as exc:
        raise ConflictError("Employee already exists or references invalid template") from exc

    return get_employee(connection, data["id"])


def list_employees(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = connection.execute(
        "SELECT * FROM employees ORDER BY id"
    ).fetchall()
    return [dict(row) for row in rows]


def get_employee(connection: sqlite3.Connection, employee_id: str) -> dict[str, Any]:
    row = connection.execute(
        "SELECT * FROM employees WHERE id = ?",
        (employee_id,),
    ).fetchone()
    if row is None:
        raise NotFoundError("Employee not found")
    return dict(row)


def update_employee(
    connection: sqlite3.Connection,
    employee_id: str,
    data: dict[str, Any],
) -> dict[str, Any]:
    fields = [field for field in EMPLOYEE_FIELDS if field != "id" and field in data]
    if not fields:
        return get_employee(connection, employee_id)

    assignments = ", ".join(f"{field} = ?" for field in fields)
    values = [data[field] for field in fields]
    values.append(employee_id)

    try:
        cursor = connection.execute(
            f"UPDATE employees SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            values,
        )
        connection.commit()
    except sqlite3.IntegrityError as exc:
        raise ConflictError("Employee update conflicts with existing data") from exc

    if cursor.rowcount == 0:
        raise NotFoundError("Employee not found")
    return get_employee(connection, employee_id)


def delete_employee(connection: sqlite3.Connection, employee_id: str) -> None:
    cursor = connection.execute(
        "DELETE FROM employees WHERE id = ?",
        (employee_id,),
    )
    connection.commit()
    if cursor.rowcount == 0:
        raise NotFoundError("Employee not found")

