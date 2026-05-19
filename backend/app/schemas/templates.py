from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class TemplateBase(BaseModel):
    name: str
    formula: str
    note: str = ""


class TemplateCreate(TemplateBase):
    id: str


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    formula: Optional[str] = None
    note: Optional[str] = None


class TemplateResponse(TemplateCreate):
    created_at: str
    updated_at: str

