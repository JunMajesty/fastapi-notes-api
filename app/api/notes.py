"""Notes router, adapted from upstream app/api/notes.py.

Route paths are unchanged from upstream. Added: `limit`/`offset` query params
on the list endpoint so pagination is actually usable over HTTP.
"""
from typing import List

from fastapi import APIRouter, HTTPException, Path, Query

from app.api import crud
from app.api.models import NoteDB, NoteSchema

router = APIRouter()


@router.post("/", response_model=NoteDB, status_code=201)
async def create_note(payload: NoteSchema):
    note_id = await crud.post(payload)
    return {
        "id": note_id,
        "title": payload.title,
        "description": payload.description,
    }


@router.get("/", response_model=List[NoteDB])
async def read_all_notes(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    return await crud.get_all(limit=limit, offset=offset)


@router.get("/meta/count")
async def notes_count():
    """ADDED endpoint: total number of notes, for pagination metadata."""
    row = await crud.count()
    return {"count": row["count_1"] if row else 0}


@router.get("/{id}/", response_model=NoteDB)
async def read_note(id: int = Path(..., gt=0)):
    note = await crud.get(id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@router.put("/{id}/", response_model=NoteDB)
async def update_note(payload: NoteSchema, id: int = Path(..., gt=0)):
    note = await crud.get(id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    await crud.put(id, payload)
    return {
        "id": id,
        "title": payload.title,
        "description": payload.description,
    }


@router.delete("/{id}/", response_model=NoteDB)
async def delete_note(id: int = Path(..., gt=0)):
    note = await crud.get(id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    await crud.delete(id)
    return note
