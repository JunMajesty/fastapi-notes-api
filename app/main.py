"""App entrypoint, adapted from upstream app/main.py.

Upstream used the deprecated `@app.on_event("startup"/"shutdown")`. This fork
uses the lifespan context manager, the current FastAPI/Starlette idiom.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import notes, ping
from app.db import database, engine, metadata


@asynccontextmanager
async def lifespan(app: FastAPI):
    metadata.create_all(engine)
    await database.connect()
    yield
    await database.disconnect()


app = FastAPI(title="Notes API (fork)", lifespan=lifespan)

app.include_router(ping.router)
app.include_router(notes.router, prefix="/notes", tags=["notes"])
