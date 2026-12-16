"""Integration tests against a real SQLite database.

Upstream tests monkeypatched every crud function, so no SQL ever ran. These
tests exercise the full HTTP -> crud -> database path, which is why they can
catch real defects (e.g. pagination, count) that mocks would hide.
"""


def test_ping(client):
    r = client.get("/ping")
    assert r.status_code == 200
    assert r.json() == {"ping": "pong!"}


def test_create_and_read_note(client):
    payload = {"title": "something", "description": "something else"}
    r = client.post("/notes/", json=payload)
    assert r.status_code == 201
    assert r.json()["title"] == "something"

    note_id = r.json()["id"]
    r = client.get(f"/notes/{note_id}/")
    assert r.status_code == 200
    assert r.json()["description"] == "something else"


def test_create_note_invalid_payload(client):
    assert client.post("/notes/", json={"title": "ab"}).status_code == 422
    assert client.post("/notes/", json={"title": "abc", "description": "x"}).status_code == 422


def test_read_missing_note(client):
    r = client.get("/notes/999/")
    assert r.status_code == 404
    assert r.json()["detail"] == "Note not found"


def test_read_note_invalid_id(client):
    assert client.get("/notes/0/").status_code == 422


def test_update_note(client):
    note_id = client.post(
        "/notes/", json={"title": "original", "description": "original desc"}
    ).json()["id"]
    r = client.put(
        f"/notes/{note_id}/", json={"title": "updated", "description": "updated desc"}
    )
    assert r.status_code == 200
    assert r.json()["title"] == "updated"
    assert client.get(f"/notes/{note_id}/").json()["title"] == "updated"


def test_delete_note(client):
    note_id = client.post(
        "/notes/", json={"title": "to delete", "description": "delete desc"}
    ).json()["id"]
    assert client.delete(f"/notes/{note_id}/").status_code == 200
    assert client.get(f"/notes/{note_id}/").status_code == 404


def test_pagination_and_count(client):
    for i in range(10):
        client.post(
            "/notes/", json={"title": f"note {i:02d}", "description": f"desc {i:02d}"}
        )

    assert client.get("/notes/meta/count").json()["count"] == 10

    page = client.get("/notes/", params={"limit": 3, "offset": 0}).json()
    assert len(page) == 3

    page2 = client.get("/notes/", params={"limit": 3, "offset": 3}).json()
    assert len(page2) == 3
    assert {n["id"] for n in page}.isdisjoint({n["id"] for n in page2})


def test_pagination_rejects_bad_params(client):
    assert client.get("/notes/", params={"limit": 0}).status_code == 422
    assert client.get("/notes/", params={"offset": -1}).status_code == 422
