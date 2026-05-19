from __future__ import annotations

from sqlite3 import Connection

from fastapi import APIRouter, Depends

from backend.app.api.dependencies import get_db
from backend.app.schemas.payroll_results import PayrollResultResponse
from backend.app.services import payroll_calculation


router = APIRouter(prefix="/payroll", tags=["payroll"])


@router.post("/calculate/{payroll_input_id}", response_model=PayrollResultResponse)
def calculate_payroll(payroll_input_id: int, db: Connection = Depends(get_db)):
    # 計算會自動保存 payroll_results，重複呼叫代表重新計算。
    return payroll_calculation.calculate_payroll(db, payroll_input_id)


@router.get("/results", response_model=list[PayrollResultResponse])
def list_payroll_results(db: Connection = Depends(get_db)):
    return payroll_calculation.list_payroll_results(db)


@router.get("/results/{result_id}", response_model=PayrollResultResponse)
def get_payroll_result(result_id: int, db: Connection = Depends(get_db)):
    return payroll_calculation.get_payroll_result(db, result_id)


@router.get("/inputs/{payroll_input_id}/result", response_model=PayrollResultResponse)
def get_payroll_result_by_input(payroll_input_id: int, db: Connection = Depends(get_db)):
    return payroll_calculation.get_payroll_result_by_input(db, payroll_input_id)

