# MiniTrack — Claude Code project context

MiniTrack is a minimalist team task tracker (FastAPI + SQLite). It is the Day 3
practice repo for K21 Academy Course 2606. Keep it small and readable.

## Stack & layout
- Python 3.11+, FastAPI, plain `sqlite3` (no ORM, no Docker, no
  third-party/paid API keys — MiniTrack does have its own `X-API-Key` auth,
  see below).
- `app/main.py` — `create_app()` factory + `lifespan` (composition root).
- `app/api/` — routers (`health`, `tasks`) + dependency wiring (`deps.py`).
- `app/schemas/` — Pydantic request/response models + validation.
- `app/services/` — business logic, framework-agnostic (no FastAPI imports).
- `app/data/` — the only code that touches SQLite (`TaskRepository`).
- `app/core/` — config, logging, `X-API-Key` auth, shared error helpers.
- `app/db.py` — **deprecated facade** over `app/data/task_repository.py`,
  kept only for `seed_data.py` and legacy tests. Don't add new callers.
- `tests/unit/` — schema + service tests, no sqlite, no HTTP.
- `tests/integration/` — `TestClient`-driven HTTP tests (real tmp-path sqlite).
- `ARCHITECTURE.md` — the layered design; structural source of truth.
- `spec.md` — behavioral contracts (auth, status codes, validation) the
  `.claude/agents/code-reviewer.md` subagent checks against.
- The DB file `minitrack.db` is created on first run and is gitignored.
- `.env` (copy from `.env.example`) holds `MINITRACK_API_KEYS`; also gitignored.

## Commands
- Install:  `pip install -r requirements.txt`
- Configure: `cp .env.example .env` and set `MINITRACK_API_KEYS`
- Run:      `uvicorn app.main:app --reload`  → docs at http://127.0.0.1:8000/docs
- Seed:     `python seed_data.py`
- Test:     `pytest -q`

## Conventions
- All database access goes through `app/data/task_repository.py`. Routers
  never open SQLite directly, and never even import it — go through
  `app/services/task_service.py`.
- Every `/tasks*` route requires the `X-API-Key` header (see
  `app/core/security.py`); `GET /health` stays public.
- Endpoints return the affected task as JSON; missing IDs raise
  `HTTPException(404)` (via `app/core/errors.raise_not_found`).
- Prefer FastAPI/Pydantic idioms (typed request models, `response_model`).
- Keep functions small; match the existing style in each layer.

## Definition of done (for any change)
YOU MUST give every change a way to be verified:
- A new/changed endpoint ships with at least one test — `tests/unit/` if it
  doesn't need sqlite/HTTP, `tests/integration/` otherwise.
- `pytest -q` passes before a change is considered complete.
- Run the app and hit `/docs` to confirm new routes appear with the correct
  auth requirement.
- If behavior changed, update `spec.md` (and `ARCHITECTURE.md` if the layering
  changed) in the same change.

## Lab gaps (closed — reference solution)
This copy has the original four lab gaps already implemented. See
`Nakoba Prod Implementation steps/` for the click-by-click PIRV walkthrough
mentees can follow to reproduce each change from scratch on their own clone:
1. `DELETE /tasks/{id}` + repository-level delete.
2. `POST`/`PATCH /tasks` validate input (blank title rejected, priority constrained to `low|medium|high`).
3. `tests/` has a pytest suite covering all routes.
4. The `completed` query param on `GET /tasks` filters results.

Steps 1–9 in that folder document the original flat `app/main.py` +
`app/db.py` structure. Step 10 documents the later layered-architecture +
`X-API-Key` auth refactor described above.
