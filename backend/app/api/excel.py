from __future__ import annotations

from sqlite3 import Connection

from fastapi import APIRouter, Body, Depends, Query
from fastapi.responses import StreamingResponse

from backend.app.api.dependencies import get_db
from backend.app.schemas.excel import PayrollImportResponse
from backend.app.services import excel as excel_service


router = APIRouter(prefix="/excel", tags=["excel"])


@router.get("/payroll/export")
def export_payroll_month(
    payroll_month: str = Query(pattern=r"^\d{4}-\d{2}$"),
    db: Connection = Depends(get_db),
):
    content = excel_service.export_payroll_month(db, payroll_month)
    filename = f"payroll_{payroll_month}.xlsx"
    return _excel_response(content, filename)


@router.get("/employees/export")
def export_employees(
    employee_id: str | None = None,
    db: Connection = Depends(get_db),
):
    content = excel_service.export_employees(db, employee_id)
    filename = f"employee_{employee_id}.xlsx" if employee_id else "employees.xlsx"
    return _excel_response(content, filename)


@router.post("/payroll/import", response_model=PayrollImportResponse)
def import_payroll_inputs(
    content: bytes = Body(media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
    confirm: bool = False,
    db: Connection = Depends(get_db),
):
    return excel_service.import_payroll_inputs(db, content, confirm)


def _excel_response(content: bytes, filename: str) -> StreamingResponse:
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return StreamingResponse(
        iter([content]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )

