# 10. Layered architecture refactor + X-API-Key auth

**Goal:** split the flat `app/main.py` + `app/db.py` from steps 1–9 into a
layered architecture (`api → services → data`, plus `schemas`/`core`), and
add real `X-API-Key` auth on every `/tasks*` route.

This step is bigger than 4–7 — it touches ~20 files instead of one or two —
so Option B below is click-by-click for every file, same as the earlier
steps, just longer. Work through it in the order given; each part only
depends on the parts before it.

## Why this refactor

`app/main.py` mixed HTTP routing, validation schemas, and business logic in
one file, and `app/db.py` was the only thing standing between that file and
raw SQL. That was fine for a 111-line lab app. As soon as you imagine a
second data model, a second auth mechanism, or wanting to unit-test business
logic without spinning up sqlite, the flat shape gets in the way.

The layered shape fixes that: `app/services/` contains business logic that
knows nothing about FastAPI or SQLite, so it's testable with a fake
in-memory repository. `app/api/` is now *only* HTTP wiring. `app/data/` is
the only place SQL exists. `app/core/` holds cross-cutting concerns
(config, logging, error helpers) — which is why it's also the natural home
for the new `X-API-Key` auth.

## Option A — Use Claude Code (PIRV loop)

1. In VS Code's terminal, launch Claude Code:
   ```powershell
   claude
   ```
2. Paste this prompt:
   > Refactor the app into a layered architecture: app/api/ (routers +
   > dependency wiring), app/schemas/ (Pydantic models), app/services/
   > (framework-agnostic business logic), app/data/ (the only code touching
   > SQLite, as an injectable TaskRepository class), and app/core/ (config,
   > logging, X-API-Key auth via a MINITRACK_API_KEYS env var, shared error
   > helpers). Keep app/db.py as a deprecated facade over the new data layer
   > for seed_data.py and legacy tests. Split tests/ into unit/ (schema +
   > service tests against a fake repository, no sqlite) and integration/
   > (TestClient HTTP tests against a real tmp-path sqlite file, including
   > auth). Add ARCHITECTURE.md and spec.md documenting the design and
   > behavioral contracts. Follow CLAUDE.md's conventions and definition of
   > done.
3. This is a big diff — review it in pieces (`app/core/` and `app/data/`
   first, then `app/services/` and `app/schemas/`, then `app/api/` and
   `app/main.py`, then `tests/`) rather than approving it all at once.
4. Confirm `pytest -q` passes and `/docs` shows the padlock icon on every
   `/tasks*` route but not on `/health`.

## Option B — Write it by hand

### 10.1 Create the new folders

In VS Code's Explorer, right-click the `app` folder → **New Folder**, and
create four: `core`, `data`, `schemas`, `services`. Inside `app/api`, create
one more folder: `routers`. Or, in the terminal:

```powershell
New-Item -ItemType Directory app\core, app\data, app\schemas, app\services, app\api, app\api\routers
```

Every one of these packages needs an empty `__init__.py` so Python treats it
as a package. Create empty files (VS Code: right-click folder → **New
File**) at:
- `app\core\__init__.py`
- `app\data\__init__.py`
- `app\schemas\__init__.py`
- `app\services\__init__.py`
- `app\api\__init__.py`
- `app\api\routers\__init__.py`

### 10.2 `app/core/` — config, security, logging, errors

Create `app/core/config.py`:
```python
"""App configuration, loaded from the environment (and a local .env if present)."""
from dataclasses import dataclass, field
from functools import lru_cache
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    api_keys: frozenset[str] = field(default_factory=frozenset)
    log_level: str = "INFO"


def _load_api_keys() -> frozenset[str]:
    raw = os.environ.get("MINITRACK_API_KEYS", "")
    return frozenset(key.strip() for key in raw.split(",") if key.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings(
        api_keys=_load_api_keys(),
        log_level=os.environ.get("MINITRACK_LOG_LEVEL", "INFO"),
    )
```

Create `app/core/security.py`:
```python
"""X-API-Key auth for /tasks routes. /health stays public."""
import secrets

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader

from app.core.config import Settings, get_settings

_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(
    api_key: str | None = Security(_api_key_header),
    settings: Settings = Depends(get_settings),
) -> None:
    if api_key and any(secrets.compare_digest(api_key, valid) for valid in settings.api_keys):
        return
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing API key",
    )
```

Create `app/core/logging.py`:
```python
"""Root logger setup for the app."""
import logging

from app.core.config import get_settings


def configure_logging() -> None:
    logging.basicConfig(
        level=get_settings().log_level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
```

Create `app/core/errors.py`:
```python
"""Shared error-raising helpers for routers."""
from typing import NoReturn

from fastapi import HTTPException


def raise_not_found(detail: str = "Task not found") -> NoReturn:
    raise HTTPException(status_code=404, detail=detail)
```

### 10.3 `app/data/` — the only code that touches SQLite

Create `app/data/connection.py` — this is the `_connect`/schema half of the
old `app/db.py`, unchanged except it now takes `db_path` as a parameter
instead of reading a module-level global:
```python
"""Raw sqlite3 connection + schema for MiniTrack.

Plain sqlite3 from the standard library — no ORM, no server, no Docker.
"""
import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent.parent / "minitrack.db"

_SCHEMA = """
    CREATE TABLE IF NOT EXISTS tasks (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        title       TEXT    NOT NULL,
        description TEXT,
        priority    TEXT    NOT NULL DEFAULT 'medium',
        completed   INTEGER NOT NULL DEFAULT 0
    )
"""


def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(_SCHEMA)
    return conn


def init_db(db_path: Path) -> None:
    with connect(db_path) as conn:
        conn.execute(_SCHEMA)
```

Create `app/data/task_repository.py` — the old `db.py` CRUD functions, moved
onto a class so a test can construct one pointed at a throwaway file instead
of monkeypatching a global:
```python
"""The only class that touches SQLite for tasks."""
import sqlite3
from pathlib import Path
from typing import Optional

from app.data.connection import DEFAULT_DB_PATH, connect, init_db


def _row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "priority": row["priority"],
        "completed": bool(row["completed"]),
    }


class TaskRepository:
    def __init__(self, db_path: Path = DEFAULT_DB_PATH):
        self.db_path = db_path

    def init(self) -> None:
        init_db(self.db_path)

    def get_all(self, completed: Optional[bool] = None) -> list[dict]:
        with connect(self.db_path) as conn:
            if completed is None:
                rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM tasks WHERE completed = ? ORDER BY id",
                    (1 if completed else 0,),
                ).fetchall()
            return [_row_to_dict(r) for r in rows]

    def get(self, task_id: int) -> Optional[dict]:
        with connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
            return _row_to_dict(row) if row else None

    def create(self, title: str, description: Optional[str], priority: str) -> dict:
        with connect(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO tasks (title, description, priority) VALUES (?, ?, ?)",
                (title, description, priority),
            )
            conn.commit()
            new_id = cur.lastrowid
        return self.get(new_id)  # type: ignore[return-value]

    def update(
        self, task_id: int, title: str, description: Optional[str], priority: str
    ) -> Optional[dict]:
        if self.get(task_id) is None:
            return None
        with connect(self.db_path) as conn:
            conn.execute(
                "UPDATE tasks SET title = ?, description = ?, priority = ? WHERE id = ?",
                (title, description, priority, task_id),
            )
            conn.commit()
        return self.get(task_id)

    def set_completed(self, task_id: int, completed: bool) -> Optional[dict]:
        if self.get(task_id) is None:
            return None
        with connect(self.db_path) as conn:
            conn.execute(
                "UPDATE tasks SET completed = ? WHERE id = ?",
                (1 if completed else 0, task_id),
            )
            conn.commit()
        return self.get(task_id)

    def delete(self, task_id: int) -> bool:
        with connect(self.db_path) as conn:
            cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
            return cur.rowcount > 0
```

### 10.4 `app/schemas/task.py` — moved verbatim from `app/main.py`

```python
"""Pydantic request/response models for tasks."""
from typing import Literal, Optional

from pydantic import BaseModel, field_validator


class TaskIn(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Literal["low", "medium", "high"] = "medium"

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("title must not be blank")
        return v


class TaskUpdate(TaskIn):
    pass


class Task(TaskIn):
    id: int
    completed: bool = False
```

### 10.5 `app/services/task_service.py` — business logic, framework-agnostic

```python
"""Task business logic. Framework-agnostic: no FastAPI/HTTP concerns here.

Takes any object exposing the same methods as TaskRepository (or
FakeTaskRepository in tests) — duck-typed, no ABC needed for a repo this
small.
"""
from typing import Optional


class TaskService:
    def __init__(self, repository):
        self._repo = repository

    def list_tasks(self, completed: Optional[bool] = None) -> list[dict]:
        return self._repo.get_all(completed=completed)

    def get_task(self, task_id: int) -> Optional[dict]:
        return self._repo.get(task_id)

    def create_task(self, title: str, description: Optional[str], priority: str) -> dict:
        return self._repo.create(title, description, priority)

    def update_task(
        self, task_id: int, title: str, description: Optional[str], priority: str
    ) -> Optional[dict]:
        return self._repo.update(task_id, title, description, priority)

    def complete_task(self, task_id: int) -> Optional[dict]:
        return self._repo.set_completed(task_id, True)

    def delete_task(self, task_id: int) -> bool:
        return self._repo.delete(task_id)
```

### 10.6 `app/api/` — routers + dependency wiring

Create `app/api/deps.py`:
```python
"""Dependency wiring for routers: repository -> service."""
from fastapi import Depends

from app.data.task_repository import TaskRepository
from app.services.task_service import TaskService

_default_repository = TaskRepository()


def get_repository() -> TaskRepository:
    return _default_repository


def get_service(repository: TaskRepository = Depends(get_repository)) -> TaskService:
    return TaskService(repository)
```

Create `app/api/routers/health.py`:
```python
"""Liveness probe. No auth required."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}
```

Create `app/api/routers/tasks.py` — the same six routes from the original
`app/main.py`, now depending on `TaskService` instead of `db`, and gated by
`require_api_key` at the router level:
```python
from typing import Optional

from fastapi import APIRouter, Depends

from app.api.deps import get_service
from app.core.errors import raise_not_found
from app.core.security import require_api_key
from app.schemas.task import Task, TaskIn
from app.services.task_service import TaskService

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    dependencies=[Depends(require_api_key)],
)


@router.get("", response_model=list[Task])
def list_tasks(
    completed: Optional[bool] = None,
    service: TaskService = Depends(get_service),
) -> list[dict]:
    return service.list_tasks(completed=completed)


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: int, service: TaskService = Depends(get_service)) -> dict:
    task = service.get_task(task_id)
    if task is None:
        raise_not_found()
    return task


@router.post("", response_model=Task, status_code=201)
def create_task(payload: TaskIn, service: TaskService = Depends(get_service)) -> dict:
    return service.create_task(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
    )


@router.patch("/{task_id}", response_model=Task)
def update_task(
    task_id: int, payload: TaskIn, service: TaskService = Depends(get_service)
) -> dict:
    task = service.update_task(
        task_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
    )
    if task is None:
        raise_not_found()
    return task


@router.post("/{task_id}/complete", response_model=Task)
def complete_task(task_id: int, service: TaskService = Depends(get_service)) -> dict:
    task = service.complete_task(task_id)
    if task is None:
        raise_not_found()
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, service: TaskService = Depends(get_service)) -> None:
    if not service.delete_task(task_id):
        raise_not_found()
```

### 10.7 Rewrite `app/main.py` as a composition root

Delete everything in `app/main.py` and replace it with:
```python
"""
MiniTrack — a minimalist team task tracker (FastAPI + SQLite).

This is the Day 3 practice repository for K21 Academy Course 2606.

Run it:
    pip install -r requirements.txt
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/docs

See ARCHITECTURE.md for the layered design (api -> services -> data).
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.deps import get_repository
from app.api.routers import health, tasks
from app.core.logging import configure_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    # Resolve through dependency_overrides (if set) so tests that override
    # get_repository with a tmp-path instance don't touch the real DB file.
    repository_factory = app.dependency_overrides.get(get_repository, get_repository)
    repository_factory().init()
    yield


def create_app() -> FastAPI:
    application = FastAPI(
        title="MiniTrack",
        description="A minimalist team task tracker — K21 Academy Day 3 practice repo.",
        version="0.2.0",
        lifespan=lifespan,
    )
    application.include_router(health.router)
    application.include_router(tasks.router)
    return application


app = create_app()
```
Notice the deprecated `@app.on_event("startup")` from the original file is
gone — that's a real `lifespan` context manager now, which also fixes a
`DeprecationWarning` you may have seen in earlier `pytest -q` runs.

### 10.8 Turn `app/db.py` into a deprecated facade

Replace the contents of `app/db.py` entirely with:
```python
"""Deprecated facade over app.data.task_repository.

Kept only so seed_data.py and any legacy code/tests that import `app.db`
directly keep working. New code should use app.data.task_repository /
app.services.task_service instead — see ARCHITECTURE.md.
"""
from typing import Optional

from app.data.connection import DEFAULT_DB_PATH
from app.data.task_repository import TaskRepository

DB_PATH = DEFAULT_DB_PATH


def _repo() -> TaskRepository:
    # Re-reads the module-level DB_PATH each call so legacy tests can still
    # do monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db").
    return TaskRepository(DB_PATH)


def init_db() -> None:
    _repo().init()


def get_all_tasks(completed: Optional[bool] = None) -> list[dict]:
    return _repo().get_all(completed=completed)


def get_task(task_id: int) -> Optional[dict]:
    return _repo().get(task_id)


def create_task(title: str, description: Optional[str], priority: str) -> dict:
    return _repo().create(title, description, priority)


def update_task(
    task_id: int, title: str, description: Optional[str], priority: str
) -> Optional[dict]:
    return _repo().update(task_id, title, description, priority)


def set_completed(task_id: int, completed: bool) -> Optional[dict]:
    return _repo().set_completed(task_id, completed)


def delete_task(task_id: int) -> bool:
    return _repo().delete(task_id)
```
`seed_data.py` doesn't need any changes — it still does `from app import db`
and calls `db.init_db()` / `db.create_task(...)`, which now quietly delegate
to `TaskRepository` underneath.

### 10.9 Add auth config: `.env.example` and `requirements.txt`

Create `.env.example` in the project root:
```
# Copy to .env and fill in your own values. .env is gitignored — never commit real keys.

# Comma-separated list of keys accepted via the X-API-Key header.
# Required for every /tasks route; /health stays public.
MINITRACK_API_KEYS=dev-key-1,dev-key-2

# Optional. One of the standard logging levels.
MINITRACK_LOG_LEVEL=INFO
```

Open `requirements.txt` and add one line at the bottom:
```
python-dotenv==1.2.2
```

Open `.gitignore` and add, right after the `minitrack.db` line:
```
# Local secrets (MINITRACK_API_KEYS etc.) — copy from .env.example
.env
```

Then create your own local `.env` (never commit this file):
```powershell
Copy-Item .env.example .env
```
Open `.env` and set `MINITRACK_API_KEYS` to whatever key(s) you want to use
locally, e.g. `MINITRACK_API_KEYS=dev-key-1`.

Install the new dependency:
```powershell
pip install -r requirements.txt
```

### 10.10 Restructure `tests/`

Create the folders (VS Code Explorer or terminal):
```powershell
New-Item -ItemType Directory tests\unit, tests\integration
New-Item -ItemType File tests\unit\__init__.py, tests\integration\__init__.py
```

Delete the old `tests/test_tasks.py` — its content is being split between
`tests/unit/test_task_service.py` and `tests/integration/test_tasks_api.py`
below.

Create `tests/unit/fakes.py` — an in-memory stand-in for `TaskRepository`
used only by unit tests, no sqlite involved:
```python
"""In-memory stand-in for TaskRepository — no sqlite involved."""
from typing import Optional


class FakeTaskRepository:
    def __init__(self):
        self._tasks: dict[int, dict] = {}
        self._next_id = 1

    def get_all(self, completed: Optional[bool] = None) -> list[dict]:
        tasks = sorted(self._tasks.values(), key=lambda t: t["id"])
        if completed is None:
            return tasks
        return [t for t in tasks if t["completed"] == completed]

    def get(self, task_id: int) -> Optional[dict]:
        return self._tasks.get(task_id)

    def create(self, title: str, description: Optional[str], priority: str) -> dict:
        task = {
            "id": self._next_id,
            "title": title,
            "description": description,
            "priority": priority,
            "completed": False,
        }
        self._tasks[task["id"]] = task
        self._next_id += 1
        return task

    def update(
        self, task_id: int, title: str, description: Optional[str], priority: str
    ) -> Optional[dict]:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        task.update(title=title, description=description, priority=priority)
        return task

    def set_completed(self, task_id: int, completed: bool) -> Optional[dict]:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        task["completed"] = completed
        return task

    def delete(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None
```

Create `tests/unit/test_schemas.py`:
```python
import pytest
from pydantic import ValidationError

from app.schemas.task import TaskIn


def test_blank_title_rejected():
    with pytest.raises(ValidationError):
        TaskIn(title="   ")


def test_invalid_priority_rejected():
    with pytest.raises(ValidationError):
        TaskIn(title="Ship it", priority="urgent!!")


def test_valid_task_in():
    task = TaskIn(title="Write docs", priority="high")
    assert task.title == "Write docs"
    assert task.priority == "high"
    assert task.description is None
```

Create `tests/unit/test_task_service.py`:
```python
from app.services.task_service import TaskService
from tests.unit.fakes import FakeTaskRepository


def _service() -> TaskService:
    return TaskService(FakeTaskRepository())


def test_create_and_get_task():
    service = _service()
    created = service.create_task("Write docs", None, "high")
    assert service.get_task(created["id"]) == created


def test_get_missing_task_returns_none():
    assert _service().get_task(999) is None


def test_list_tasks_filters_by_completed():
    service = _service()
    done = service.create_task("Done task", None, "medium")
    service.complete_task(done["id"])
    service.create_task("Open task", None, "medium")

    assert [t["title"] for t in service.list_tasks(completed=True)] == ["Done task"]
    assert [t["title"] for t in service.list_tasks(completed=False)] == ["Open task"]


def test_update_missing_task_returns_none():
    assert _service().update_task(999, "x", None, "low") is None


def test_delete_task():
    service = _service()
    created = service.create_task("Temp", None, "low")
    assert service.delete_task(created["id"]) is True
    assert service.get_task(created["id"]) is None


def test_delete_missing_task_returns_false():
    assert _service().delete_task(999) is False
```

Replace `tests/conftest.py` entirely:
```python
import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_repository
from app.core.config import Settings, get_settings
from app.data.task_repository import TaskRepository
from app.main import app

TEST_API_KEY = "test-key"


@pytest.fixture
def repository(tmp_path):
    """A TaskRepository backed by a throwaway sqlite file, isolated per test."""
    repo = TaskRepository(tmp_path / "test.db")
    repo.init()
    return repo


@pytest.fixture
def client(repository):
    """Authenticated TestClient wired to the isolated repository."""
    app.dependency_overrides[get_repository] = lambda: repository
    app.dependency_overrides[get_settings] = lambda: Settings(api_keys=frozenset({TEST_API_KEY}))
    with TestClient(app, headers={"X-API-Key": TEST_API_KEY}) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def unauthenticated_client(repository):
    """Same wiring as `client`, but without the X-API-Key header."""
    app.dependency_overrides[get_repository] = lambda: repository
    app.dependency_overrides[get_settings] = lambda: Settings(api_keys=frozenset({TEST_API_KEY}))
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
```

Create `tests/integration/test_health.py`:
```python
def test_health_requires_no_auth(unauthenticated_client):
    resp = unauthenticated_client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
```

Create `tests/integration/test_tasks_api.py` — this is the old
`tests/test_tasks.py` content, unchanged, plus two new auth tests at the
bottom:
```python
from fastapi.testclient import TestClient

from app.api.deps import get_repository
from app.core.config import Settings, get_settings
from app.main import app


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


def test_missing_api_key_rejected(unauthenticated_client):
    resp = unauthenticated_client.get("/tasks")
    assert resp.status_code == 401


def test_invalid_api_key_rejected(repository):
    app.dependency_overrides[get_repository] = lambda: repository
    app.dependency_overrides[get_settings] = lambda: Settings(api_keys=frozenset({"real-key"}))
    try:
        with TestClient(app, headers={"X-API-Key": "wrong-key"}) as bad_client:
            resp = bad_client.get("/tasks")
    finally:
        app.dependency_overrides.clear()
    assert resp.status_code == 401
```

Create `tests/integration/test_legacy_db_facade.py` — a regression guard for
the deprecated `app.db` facade:
```python
"""Regression guard for the deprecated app.db facade (kept for seed_data.py)."""
from app import db


def test_facade_create_get_delete(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "legacy.db")
    db.init_db()

    created = db.create_task("Legacy task", "via app.db", "medium")
    assert db.get_task(created["id"])["title"] == "Legacy task"

    updated = db.update_task(created["id"], "Renamed", None, "low")
    assert updated["title"] == "Renamed"

    completed = db.set_completed(created["id"], True)
    assert completed["completed"] is True

    assert db.delete_task(created["id"]) is True
    assert db.get_task(created["id"]) is None
```

## Verify this step manually

```powershell
pytest -q
```
Expected output:
```
.......................                                                  [100%]
23 passed in 0.6s
```

```powershell
uvicorn app.main:app --reload
```
In a second terminal:
```powershell
# no key -> expect 401
curl -i http://127.0.0.1:8000/tasks

# valid key -> expect 200
curl -i http://127.0.0.1:8000/tasks -H "X-API-Key: dev-key-1"

# health needs no key -> expect 200
curl -i http://127.0.0.1:8000/health
```
Open **http://127.0.0.1:8000/docs**: every route under `/tasks` should show
a padlock icon; `/health` should not.

```powershell
python seed_data.py
```
Confirm this still runs without error (it goes through the `app.db` facade)
and that `GET /tasks -H "X-API-Key: dev-key-1"` now returns the 4 seeded
tasks.

Stop the server (`Ctrl+C`) when done.

Next: [09-Push-To-Your-Own-GitHub.md](09-Push-To-Your-Own-GitHub.md) if you
haven't already, or you're done.
