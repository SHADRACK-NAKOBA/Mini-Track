# 6. Gap #3 — Write the pytest suite

**Goal:** a `tests/` package that exercises every route, using an isolated
throwaway SQLite file per test (never touching your real `minitrack.db`).

## Option A — Use Claude Code (PIRV loop)

In `claude`, paste:
> Create a `tests/` package for MiniTrack using `pytest` and
> `fastapi.testclient.TestClient`. Add a `conftest.py` with an autouse
> fixture that points `app.db.DB_PATH` at a pytest `tmp_path` file so tests
> never touch the real `minitrack.db`, plus a `client` fixture. Then write
> `tests/test_tasks.py` covering: health check, creating a task, rejecting a
> blank title, rejecting an invalid priority, 404 on a missing task,
> filtering `GET /tasks` by `completed`, updating a task, completing a task,
> and deleting a task (including delete-then-404, and deleting a
> non-existent id). Follow the conventions in CLAUDE.md.

Review the diff, then run `pytest -q` and make sure everything is green
before moving on.

## Option B — Write it by hand

### `tests/__init__.py`
Create an empty file at `tests/__init__.py` (no content needed).

### `tests/conftest.py`

```python
import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app


@pytest.fixture(autouse=True)
def _isolated_db(tmp_path, monkeypatch):
    """Point db.DB_PATH at a throwaway file per test so tests never touch
    the real minitrack.db and don't leak state between each other."""
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    db.init_db()
    yield


@pytest.fixture
def client():
    return TestClient(app)
```

### `tests/test_tasks.py`

```python
def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_task(client):
    resp = client.post("/tasks", json={"title": "Write docs", "priority": "high"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == "Write docs"
    assert body["priority"] == "high"
    assert body["completed"] is False
    assert "id" in body


def test_create_task_blank_title_rejected(client):
    resp = client.post("/tasks", json={"title": "   "})
    assert resp.status_code == 422


def test_create_task_invalid_priority_rejected(client):
    resp = client.post("/tasks", json={"title": "Ship it", "priority": "urgent!!"})
    assert resp.status_code == 422


def test_get_task_not_found(client):
    resp = client.get("/tasks/999")
    assert resp.status_code == 404


def test_get_task_found(client):
    created = client.post("/tasks", json={"title": "Read a book"}).json()
    resp = client.get(f"/tasks/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Read a book"


def test_list_tasks_filters_by_completed(client):
    done = client.post("/tasks", json={"title": "Done task"}).json()
    client.post(f"/tasks/{done['id']}/complete")
    client.post("/tasks", json={"title": "Open task"})

    only_completed = client.get("/tasks", params={"completed": True}).json()
    only_open = client.get("/tasks", params={"completed": False}).json()

    assert [t["title"] for t in only_completed] == ["Done task"]
    assert [t["title"] for t in only_open] == ["Open task"]


def test_update_task(client):
    created = client.post("/tasks", json={"title": "Old title"}).json()
    resp = client.patch(
        f"/tasks/{created['id']}",
        json={"title": "New title", "priority": "low"},
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "New title"
    assert resp.json()["priority"] == "low"


def test_complete_task(client):
    created = client.post("/tasks", json={"title": "Finish lab"}).json()
    resp = client.post(f"/tasks/{created['id']}/complete")
    assert resp.status_code == 200
    assert resp.json()["completed"] is True


def test_delete_task(client):
    created = client.post("/tasks", json={"title": "Temp task"}).json()
    resp = client.delete(f"/tasks/{created['id']}")
    assert resp.status_code == 204

    follow_up = client.get(f"/tasks/{created['id']}")
    assert follow_up.status_code == 404


def test_delete_task_not_found(client):
    resp = client.delete("/tasks/999")
    assert resp.status_code == 404
```

> Note: `test_delete_task_not_found` and gap #1's DELETE route, and
> `test_create_task_invalid_priority_rejected`/`test_create_task_blank_title_rejected`
> and gap #2's validation, only pass once you've completed steps 4 and 5.
> `test_list_tasks_filters_by_completed` only passes once you've completed
> step 7 (next file). If you're doing steps in order that's expected —
> otherwise run the earlier steps first.

## Verify this step manually

```powershell
pytest -q
```
You should eventually see `11 passed` once all four gaps are closed (steps
4, 5, and 7 alongside this one).

Next: [07-Implement-Gap4-Completed-Filter.md](07-Implement-Gap4-Completed-Filter.md)
