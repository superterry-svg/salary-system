from __future__ import annotations

from sqlite3 import Connection

from fastapi import APIRouter, Depends, status

from backend.app.api.dependencies import get_db
from backend.app.schemas.payroll_inputs import (
    PayrollInputCreate,
    PayrollInputResponse,
    PayrollInputUpdate,
)
from backend.app.services import payroll_inputs as payroll_input_service


router = APIRouter(prefix="/payroll-inputs", tags=["payroll inputs"])


@router.post("", response_model=PayrollInputResponse, status_code=status.HTTP_201_CREATED)
def create_payroll_input(payload: PayrollInputCreate, db: Connection = Depends(get_db)):
    return payroll_input_service.create_payroll_input(db, payload.model_dump())


@router.get("", response_model=list[PayrollInputResponse])
def list_payroll_inputs(db: Connection = Depends(get_db)):
    return payroll_input_service.list_payroll_inputs(db)


@router.get("/{payroll_input_id}", response_model=PayrollInputResponse)
def get_payroll_input(payroll_input_id: int, db: Connection = Depends(get_db)):
    return payroll_input_service.get_payroll_input(db, payroll_input_id)


@router.put("/{payroll_input_id}", response_model=PayrollInputResponse)
def update_payroll_input(
    payroll_input_id: int,
    payload: PayrollInputUpdate,
    db: Connection = Depends(get_db),
):
    return payroll_input_service.update_payroll_input(
        db,
        payroll_input_id,
        payload.model_dump(exclude_unset=True),
    )


@router.delete("/{payroll_input_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_payroll_input(payroll_input_id: int, db: Connection = Depends(get_db)):
    payroll_input_service.delete_payroll_input(db, payroll_input_id)
    return None

