"""CRUD layer, adapted from upstream app/api/crud.py.

Two real improvements over upstream:
1. get_all() gains server-side limit/offset pagination. Upstream fetched the
   ENTIRE table on every list request, which is an unbounded-query risk.
2. get_all() orders by created_date DESC for a deterministic, useful listing.

Every query still goes through the same `databases` query builder.
"""
from sqlalchemy import func, select

from app.api.models import NoteSchema
from app.db import database, notes


async def post(payload: NoteSchema):
    query = notes.insert().values(
        title=payload.title, description=payload.description
    )
    return await database.execute(query=query)


async def get(id: int):
    query = notes.select().where(id == notes.c.id)
    return await database.fetch_one(query=query)


async def get_all(limit: int = 100, offset: int = 0):
    query = (
        notes.select()
        .order_by(notes.c.created_date.desc(), notes.c.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return await database.fetch_all(query=query)


async def count():
    """ADDED: total row count for pagination metadata."""
    query = select(func.count()).select_from(notes)
    return await database.fetch_one(query=query)


async def put(id: int, payload: NoteSchema):
    query = (
        notes.update()
        .where(id == notes.c.id)
        .values(title=payload.title, description=payload.description)
        .returning(notes.c.id)
    )
    return await database.execute(query=query)


async def delete(id: int):
    query = notes.delete().where(id == notes.c.id)
    return await database.execute(query=query)
