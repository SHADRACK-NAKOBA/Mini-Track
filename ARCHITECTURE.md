# MiniTrack — Architecture

This is the structural source of truth for the layered design. If code and
this doc disagree, treat that as a bug — either the code drifted or this doc
needs updating in the same change.

## Layers and dependency direction

```
app/api/        (routers, HTTP concerns, dependency wiring)
   |
   v  depends on
app/services/    (business logic, framework-agnostic)
   |
   v  depends on
app/data/        (the only code that touches SQLite)

app/schemas/    used by api (request/response models) and, indirectly, services
app/core/       config, logging, security, error helpers — used across all layers
```

Dependencies only point downward. `app/data` never imports from `app/services`
or `app/api`; `app/services` never imports FastAPI or anything HTTP-specific.

## Modules

- **`app/api/routers/health.py`** — `GET /health`. No auth. Liveness probe.
- **`app/api/routers/tasks.py`** — all `/tasks*` routes. Every route depends
  on `require_api_key` (see `app/core/security.py`) via the router-level
  `dependencies=[...]`. Routes translate `None` results from the service into
  `HTTPException(404)` — see `app/core/errors.raise_not_found`.
- **`app/api/deps.py`** — `get_repository()` / `get_service()`. The default
  `TaskRepository()` is a module-level singleton backed by the real sqlite
  file. Tests override both with `app.dependency_overrides` (a tmp-path
  repository for integration tests, `FakeTaskRepository` for pure unit
  tests of the service).
- **`app/services/task_service.py`** — `TaskService`. Thin orchestration over
  a repository. Duck-typed: works with `TaskRepository` or
  `FakeTaskRepository`, no ABC needed at this size. Returns
  `Optional[dict]`/`bool`, same shapes the repository returns — it does not
  raise HTTP errors itself.
- **`app/data/task_repository.py`** — `TaskRepository`. The only class that
  runs SQL. Takes a `db_path` in its constructor so tests can point it at a
  throwaway file instead of the real `minitrack.db`.
- **`app/data/connection.py`** — raw `sqlite3` connection + schema DDL.
- **`app/schemas/task.py`** — `TaskIn` / `TaskUpdate` / `Task` Pydantic
  models. Validation (blank title, `priority` enum) lives here.
- **`app/core/config.py`** — `Settings` + `get_settings()`, reads
  `MINITRACK_API_KEYS` / `MINITRACK_LOG_LEVEL` from the environment (and a
  local `.env` via `python-dotenv`).
- **`app/core/security.py`** — `require_api_key` dependency: validates the
  `X-API-Key` header against `Settings.api_keys` using
  `secrets.compare_digest`. Fail-closed: no configured keys means every
  request to a protected route gets `401`.
- **`app/core/logging.py`** — `configure_logging()`, called once from the
  `app/main.py` lifespan.
- **`app/core/errors.py`** — `raise_not_found()`, a small shared 404 helper.
- **`app/main.py`** — `create_app()` factory + `lifespan` async context
  manager (initializes the DB via the — possibly overridden — repository).
  Composition root: wires routers together, nothing else lives here.
- **`app/db.py`** — **deprecated facade**. Re-exposes the old free-function
  API (`init_db`, `get_all_tasks`, `create_task`, ...) by delegating to
  `TaskRepository`, purely so `seed_data.py` and any pre-refactor tests keep
  working. Do not add new callers of `app.db` — use
  `app.data.task_repository` / `app.services.task_service` instead.

## Tests

- **`tests/unit/`** — no sqlite, no HTTP. Schema validation
  (`test_schemas.py`) and service logic against `FakeTaskRepository`
  (`test_task_service.py`, `fakes.py`).
- **`tests/integration/`** — `TestClient`-driven HTTP tests against a real
  (tmp-path) sqlite file: health, the full `/tasks` surface including auth
  (`test_tasks_api.py`, `test_health.py`), and the deprecated facade
  (`test_legacy_db_facade.py`).
- **`tests/conftest.py`** — `repository` (isolated `TaskRepository`),
  `client` (authenticated `TestClient` wired to it via
  `app.dependency_overrides`), `unauthenticated_client` (same wiring, no
  `X-API-Key` header — for testing the 401 path).

See `spec.md` for the behavioral contracts these layers must satisfy.
