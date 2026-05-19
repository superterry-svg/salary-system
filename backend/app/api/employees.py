from __future__ import annotations

from sqlite3 import Connection

from fastapi import APIRouter, Depends, status

from backend.app.api.dependencies import get_db
from backend.app.schemas.employees import EmployeeCreate, EmployeeResponse, EmployeeUpdate
from backend.app.services import employees as employee_service


router = APIRouter(prefix="/employees", tags=["employees"])


@router.post("", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(payload: EmployeeCreate, db: Connection = Depends(get_db)):
    return employee_service.create_employee(db, payload.model_dump())


@router.get("", response_model=list[EmployeeResponse])
def list_employees(db: Connection = Depends(get_db)):
    return employee_service.list_employees(db)


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: str, db: Connection = Depends(get_db)):
    return employee_service.get_employee(db, employee_id)


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: str,
    payload: EmployeeUpdate,
    db: Connection = Depends(get_db),
):
    return employee_service.update_employee(
        db,
        employee_id,
        payload.model_dump(exclude_unset=True),
    )


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: str, db: Connection = Depends(get_db)):
    employee_service.delete_employee(db, employee_id)
    return None

