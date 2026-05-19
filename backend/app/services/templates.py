from __future__ import annotations

import sqlite3
from typing import Any

from backend.app.services.errors import ConflictError, NotFoundError


TEMPLATE_FIELDS = {"id", "name", "formula", "note"}


def create_template(connection: sqlite3.Connection, data: dict[str, Any]) -> dict[str, Any]:
    fields = [field for field in TEMPLATE_FIELDS if field in data]
    placeholders = ", ".join("?" for _ in fields)
    columns = ", ".join(fields)
    values = [data[field] for field in fields]

    try:
        connection.execute(
            f"INSERT INTO salary_templates ({columns}) VALUES ({placeholders})",
            values,
        )
        connection.commit()
    except sqlite3.IntegrityError as exc:
        raise ConflictError("Template already exists") from exc

    return get_template(connection, data["id"])


def list_templates(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = connection.execute(
        "SELECT * FROM salary_templates ORDER BY id"
    ).fetchall()
    return [dict(row) for row in rows]


def get_template(connection: sqlite3.Connection, template_id: str) -> dict[str, Any]:
    row = connection.execute(
        "SELECT * FROM salary_templates WHERE id = ?",
        (template_id,),
    ).fetchone()
    if row is None:
        raise NotFoundError("Template not found")
    return dict(row)


def update_template(
    connection: sqlite3.Connection,
    template_id: str,
    data: dict[str, Any],
) -> dict[str, Any]:
    fields = [field for field in TEMPLATE_FIELDS if field != "id" and field in data]
    if not fields:
        return get_template(connection, template_id)

    assignments = ", ".join(f"{field} = ?" for field in fields)
    values = [data[field] for field in fields]
    values.append(template_id)

    cursor = connection.execute(
        f"UPDATE salary_templates SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        values,
    )
    connection.commit()
    if cursor.rowcount == 0:
        raise NotFoundError("Template not found")
    return get_template(connection, template_id)


def delete_template(connection: sqlite3.Connection, template_id: str) -> None:
    cursor = connection.execute(
        "DELETE FROM salary_templates WHERE id = ?",
        (template_id,),
    )
    connection.commit()
    if cursor.rowcount == 0:
        raise NotFoundError("Template not found")

