from __future__ import annotations

from collections.abc import Generator
from sqlite3 import Connection

from backend.app.database import get_connection, init_db


def get_db() -> Generator[Connection, None, None]:
    # API 啟動時確保本地 SQLite schema 已存在。
    init_db()
    connection = get_connection()
    try:
        yield connection
    finally:
        connection.close()

