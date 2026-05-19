from __future__ import annotations

from sqlite3 import Connection

from fastapi import APIRouter, Depends, status

from backend.app.api.dependencies import get_db
from backend.app.schemas.templates import TemplateCreate, TemplateResponse, TemplateUpdate
from backend.app.services import templates as template_service


router = APIRouter(prefix="/salary-templates", tags=["salary templates"])


@router.post("", response_model=TemplateResponse, status_code=status.HTTP_201_CREATED)
def create_template(payload: TemplateCreate, db: Connection = Depends(get_db)):
    return template_service.create_template(db, payload.model_dump())


@router.get("", response_model=list[TemplateResponse])
def list_templates(db: Connection = Depends(get_db)):
    return template_service.list_templates(db)


@router.get("/{template_id}", response_model=TemplateResponse)
def get_template(template_id: str, db: Connection = Depends(get_db)):
    return template_service.get_template(db, template_id)


@router.put("/{template_id}", response_model=TemplateResponse)
def update_template(
    template_id: str,
    payload: TemplateUpdate,
    db: Connection = Depends(get_db),
):
    return template_service.update_template(
        db,
        template_id,
        payload.model_dump(exclude_unset=True),
    )


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(template_id: str, db: Connection = Depends(get_db)):
    template_service.delete_template(db, template_id)
    return None

