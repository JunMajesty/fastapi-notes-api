"""Database layer, adapted from upstream testdrivenio/fastapi-crud-async.

Upstream used PostgreSQL via `databases[postgresql]` + asyncpg. This fork uses
SQLite via aiosqlite so the whole project runs locally with zero external
services, which makes the tests and benchmark reproducible.

Upstream source: https://github.com/testdrivenio/fastapi-crud-async
Upstream author: testdriven.io
License: MIT (see LICENSE)
"""
import os

from databases import Database
from sqlalchemy import (
    Column,
    DateTime,
    Index,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
)
from sqlalchemy.sql import func

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./notes.db")

# `databases` needs an async driver; aiosqlite serves that role for SQLite.
database = Database(DATABASE_URL)

# SQLAlchemy metadata is kept for schema creation only.
engine = create_engine(
    DATABASE_URL.replace("sqlite:///", "sqlite:///"),
    connect_args={"check_same_thread": False},
)
metadata = MetaData()

notes = Table(
    "notes",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("title", String(50), nullable=False),
    Column("description", String(50), nullable=False),
    Column("created_date", DateTime, default=func.now(), nullable=False),
    # ADDED in this fork: upstream had no index. An index on created_date
    # makes the new chronological list endpoint scale (see benchmark.py).
    Index("ix_notes_created_date", "created_date"),
)
