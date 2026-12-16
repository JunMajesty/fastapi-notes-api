"""Reproducible benchmark: unbounded list vs paginated list.

The upstream `get_all()` ran `SELECT * FROM notes` with no LIMIT, so latency
grows with the whole table. This fork adds LIMIT/OFFSET. Both query shapes are
timed here on the SAME real SQLite data using the synchronous SQLAlchemy
engine, so the numbers are genuine SQL execution times.

Run: python scripts/benchmark.py
"""
import os
import statistics
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_tmpdir = tempfile.mkdtemp(prefix="notes-bench-")
os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(_tmpdir, 'bench.db')}"

from sqlalchemy import text  # noqa: E402

from app.db import engine, metadata, notes  # noqa: E402

N = 50000
ROUNDS = 50


def seed():
    metadata.create_all(engine)
    with engine.begin() as conn:
        for start in range(0, N, 1000):
            rows = [
                {"title": f"note {i:06d}", "description": f"desc {i:06d}"}
                for i in range(start, start + 1000)
            ]
            conn.execute(notes.insert(), rows)


def time_query(sql, rounds=ROUNDS):
    samples = []
    with engine.connect() as conn:
        # warm-up
        conn.execute(text(sql)).fetchall()
        for _ in range(rounds):
            t0 = time.perf_counter()
            conn.execute(text(sql)).fetchall()
            samples.append((time.perf_counter() - t0) * 1000)
    return statistics.median(samples)


def main():
    seed()

    unbounded = time_query(
        "SELECT id, title, description, created_date FROM notes"
    )
    paginated = time_query(
        "SELECT id, title, description, created_date FROM notes "
        "ORDER BY created_date DESC, id DESC LIMIT 20 OFFSET 0"
    )

    print(f"rows in table: {N}")
    print(f"rounds per query: {ROUNDS} (median reported)")
    print(f"upstream unbounded SELECT * : {unbounded:.3f} ms")
    print(f"fork paginated LIMIT 20      : {paginated:.3f} ms")
    print(f"speedup                      : {unbounded / paginated:.2f}x")
    print("note: local SQLite disk file; numbers are from this run only.")


if __name__ == "__main__":
    main()
