import os
import tempfile

import pytest

# Point the app at a throwaway SQLite file BEFORE importing the app, because
# app.db reads DATABASE_URL at import time.
_tmpdir = tempfile.mkdtemp(prefix="notes-api-test-")
os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(_tmpdir, 'test.db')}"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.db import engine, notes  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def clean_table():
    """Reset the notes table between tests using the synchronous engine."""
    with engine.begin() as conn:
        conn.execute(notes.delete())
    yield
