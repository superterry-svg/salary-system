from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from backend.app.api import employees, payroll, payroll_inputs, templates
from backend.app.services.errors import ServiceError


app = FastAPI(
    title="Offline Payroll Management System",
    version="0.1.0",
    description="本地離線工資管理系統 MVP API",
)


@app.exception_handler(ServiceError)
def handle_service_error(request: Request, exc: ServiceError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": str(exc)},
    )


@app.get("/health", tags=["system"])
def health_check():
    return {"status": "ok"}


app.include_router(employees.router)
app.include_router(templates.router)
app.include_router(payroll_inputs.router)
app.include_router(payroll.router)

