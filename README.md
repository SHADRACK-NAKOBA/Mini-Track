# MiniTrack

A minimalist team task tracker — the **Day 3 practice repository** for
K21 Academy *Course 2606: Claude AI*, Module 3 ("Designing Agents for the SDLC").

It is deliberately tiny **and deliberately incomplete**. You will close the gaps
during the labs using Claude Code and the **Plan → Implement → Review → Verify
(PIRV)** loop — no Anthropic API key required, just your Claude Pro subscription.

> MiniTrack is the same theme as the course capstone, so the muscle memory you
> build here pays off again on Day 14.

## Stack
FastAPI · plain `sqlite3` (standard library) · pytest. No ORM, no Docker, no
external services, no third-party/paid API keys.

MiniTrack does have its own lightweight auth: every `/tasks*` route requires
an `X-API-Key` header, checked against `MINITRACK_API_KEYS` (see
[Auth](#auth) below). `/health` stays public.

```
minitrack/
├─ app/
│  ├─ main.py         # create_app() factory + lifespan (composition root)
│  ├─ db.py           # deprecated facade — kept for seed_data.py + legacy tests
│  ├─ api/            # routers (health, tasks) + dependency wiring
│  ├─ schemas/        # Pydantic request/response models + validation
│  ├─ services/       # business logic (framework-agnostic)
│  ├─ data/           # the only code that touches SQLite
│  └─ core/           # config, logging, X-API-Key auth, error handling
├─ tests/
│  ├─ conftest.py      # shared fixtures (auth-aware client, fake repo)
│  ├─ unit/            # schema + service tests, no SQLite
│  └─ integration/     # TestClient-driven HTTP tests
├─ ARCHITECTURE.md    # layered design spec — the structural source of truth
├─ spec.md            # behavioral contracts the code-reviewer subagent checks
├─ CLAUDE.md          # project context Claude Code reads every session
├─ .claude/agents/    # a starter code-reviewer subagent
├─ requirements.txt
├─ .env.example       # MINITRACK_API_KEYS and other config
└─ seed_data.py       # optional demo data
```

## Run it

**Requires Python 3.11, 3.12, or 3.13.** Newer versions (3.14+) don't yet have
prebuilt wheels for the pinned `pydantic`, so `pip install` would try to compile it
from source and fail; older versions lack features the app relies on. The included
`.python-version` file pins **3.12** for pyenv/uv/asdf users, so those tools pick a
supported interpreter automatically.

Check your version first:
```bash
python3 --version    # Windows: py --list
```

Then create a virtual environment, install, and run — pick your OS:

### macOS / Linux
```bash
python3.12 -m venv .venv          # or python3.11 / python3.13
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # then set MINITRACK_API_KEYS
uvicorn app.main:app --reload
```

### Windows (PowerShell)
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env       # then set MINITRACK_API_KEYS
uvicorn app.main:app --reload
```

Open the interactive docs at **http://127.0.0.1:8000/docs**.

## Auth

Every `/tasks*` route requires an `X-API-Key` header matching one of the
comma-separated values in `MINITRACK_API_KEYS` (set in `.env`, gitignored —
copy it from `.env.example` and pick your own values). `GET /health` needs no
key. No keys configured means every keyed request gets `401` — auth is
fail-closed, not silently open.

```bash
curl http://127.0.0.1:8000/tasks -H "X-API-Key: dev-key-1"
```

Optional — load a few demo tasks:
```bash
python seed_data.py
```

### Troubleshooting
- **`Failed building wheel for pydantic-core`** / `the configured Python interpreter
  version (3.14) is newer than PyO3's maximum supported version (3.13)` — your default
  Python is 3.14+. Create the venv with a supported interpreter explicitly
  (`python3.12 -m venv .venv`, or `py -3.12 -m venv .venv` on Windows) and reinstall.
  After switching interpreters, delete the old environment first (`rm -rf .venv`, or
  `Remove-Item -Recurse -Force .venv` on Windows) so it's rebuilt against the new Python.

## Endpoints (as shipped)
| Method | Path | Auth | Notes |
|---|---|---|---|
| GET | `/health` | — | liveness check |
| GET | `/tasks` | `X-API-Key` | list tasks, optionally filtered with `?completed=true/false` |
| GET | `/tasks/{id}` | `X-API-Key` | one task, 404 if missing |
| POST | `/tasks` | `X-API-Key` | create — rejects a blank/whitespace title and any priority outside `low\|medium\|high` (422) |
| PATCH | `/tasks/{id}` | `X-API-Key` | update fields |
| POST | `/tasks/{id}/complete` | `X-API-Key` | mark complete |
| DELETE | `/tasks/{id}` | `X-API-Key` | delete a task, 204 on success, 404 if missing |

See `spec.md` for the full behavioral contract (status codes, validation rules).

## How the original lab gaps were closed
This copy of MiniTrack has the four intentional lab gaps already resolved as a
reference solution. See
[`Nakoba Prod Implementation steps/`](<Nakoba Prod Implementation steps>) for a
click-by-click walkthrough (with full code) of how each one was implemented
using the Plan → Implement → Review → Verify (PIRV) loop:
1. `DELETE /tasks/{id}` + `db.delete_task`.
2. Input validation on create/update (blank title rejected, priority constrained to `low|medium|high`).
3. A pytest suite in `tests/`.
4. The `completed` filter on `GET /tasks` is now applied.

## Tests
```bash
pytest -q
```
- `tests/unit/` — schema validation and service logic against a fake
  in-memory repository. No sqlite, no HTTP.
- `tests/integration/` — `TestClient`-driven HTTP tests against a real
  (tmp-path) sqlite file: health, the full `/tasks` surface (validation,
  filtering, update, complete, delete), auth (missing/invalid `X-API-Key`),
  and the deprecated `app.db` facade.

23 tests, all passing.

## Architecture

This repo has grown past the original flat lab shape into a small layered
architecture (`api → services → data`, plus `schemas`/`core`). See
[`ARCHITECTURE.md`](ARCHITECTURE.md) for the design and [`spec.md`](spec.md)
for the behavioral contracts each layer must satisfy — both are read by the
`.claude/agents/code-reviewer.md` subagent.
