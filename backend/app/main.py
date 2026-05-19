from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.api import employees, excel, payroll, payroll_inputs, templates
from backend.app.services.errors import ServiceError


app = FastAPI(
    title="Offline Payroll Management System",
    version="0.1.0",
    description="本地離線工資管理系統 MVP API",
)

# 前端 Vite dev server 會從 5173 呼叫後端 8000，僅開放本地來源。
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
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
app.include_router(excel.router)
