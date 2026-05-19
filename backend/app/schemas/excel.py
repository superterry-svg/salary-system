from __future__ import annotations

from pydantic import BaseModel


class ImportErrorRow(BaseModel):
    row: int
    message: str


class PayrollImportResponse(BaseModel):
    imported_count: int
    updated_count: int
    errors: list[ImportErrorRow]

