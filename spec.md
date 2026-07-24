# MiniTrack — Behavioral Contracts

Concrete, checkable contracts for every route. The `.claude/agents/code-reviewer.md`
subagent checks diffs against this file — if you change a route's behavior,
update this file in the same change.

## Auth

- Every `/tasks*` route requires a header `X-API-Key: <key>` where `<key>` is
  one of the comma-separated values in the `MINITRACK_API_KEYS` env var.
- Missing or non-matching key → `401` with `{"detail": "Invalid or missing API key"}`.
- No keys configured (`MINITRACK_API_KEYS` unset/empty) → every keyed request
  gets `401`. Auth is fail-closed, never silently open.
- `GET /health` requires no auth.

## Endpoints

| Method | Path | Auth | Success | Failure |
|---|---|---|---|---|
| GET | `/health` | none | `200 {"status": "ok"}` | — |
| GET | `/tasks` | required | `200`, list of tasks; `?completed=true\|false` filters | `401` |
| GET | `/tasks/{id}` | required | `200`, the task | `404` if id missing; `401` |
| POST | `/tasks` | required | `201`, created task | `422` on invalid body; `401` |
| PATCH | `/tasks/{id}` | required | `200`, updated task | `404` if id missing; `422` on invalid body; `401` |
| POST | `/tasks/{id}/complete` | required | `200`, task with `completed: true` | `404` if id missing; `401` |
| DELETE | `/tasks/{id}` | required | `204`, empty body | `404` if id missing; `401` |

## Validation (`app/schemas/task.py`)

- `title`: required, non-blank after `.strip()`. Blank/whitespace-only → `422`.
- `priority`: one of `low`, `medium`, `high` (default `medium`). Anything
  else → `422`.
- `description`: optional, any string or `null`.

## Task shape (response)

```json
{
  "id": 1,
  "title": "Write docs",
  "description": null,
  "priority": "medium",
  "completed": false
}
```

## Layering rules (enforced by review, not by a linter)

- Routers (`app/api/routers/`) never import `sqlite3` or touch
  `app/data/connection.py` directly — only through
  `app/services/task_service.py`.
- `app/services/` never imports `fastapi` or raises `HTTPException`.
- `app/data/` never imports from `app/services/` or `app/api/`.
- New code does not add callers of the deprecated `app/db.py` facade.

## Definition of done (unchanged from CLAUDE.md)

- New/changed endpoint ships with at least one test in `tests/unit/` or
  `tests/integration/` (whichever fits: no sqlite/HTTP → unit, otherwise
  integration).
- `pytest -q` passes.
- `/docs` shows the route with the correct auth requirement (padlock icon
  for anything under `/tasks`).
