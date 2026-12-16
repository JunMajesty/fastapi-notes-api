"""Pydantic schemas, adapted from upstream app/api/models.py.

Upstream used Pydantic v1 Field constraints. This fork keeps the same rules
(min/max length) but works with the installed Pydantic v2.
"""
from datetime import datetime

from pydantic import BaseModel, Field


class NoteSchema(BaseModel):
    title: str = Field(..., min_length=3, max_length=50)
    description: str = Field(..., min_length=3, max_length=50)


class NoteDB(NoteSchema):
    id: int
    created_date: datetime | None = None
