# 7. Gap #4 — Make the `completed` filter actually filter

**Goal:** `GET /tasks?completed=true` returns only completed tasks,
`GET /tasks?completed=false` returns only open ones, and `GET /tasks` (no
param) returns everything.

## Option A — Use Claude Code (PIRV loop)

In `claude`, paste:
> The `completed` query parameter on `GET /tasks` in `app/main.py` is
> currently accepted but ignored. Make it actually filter results. Add the
> filtering logic to `app/db.py` (routes never touch SQLite directly, per
> CLAUDE.md) by extending `get_all_tasks` to accept an optional `completed`
> argument and add a `WHERE` clause when it's not `None`.

Review the diff, then run `pytest -q` — all 11 tests should now pass.

## Option B — Write it by hand

### `app/db.py`

Find `get_all_tasks` and replace it with:

```python
def get_all_tasks(completed: Optional[bool] = None) -> list[dict]:
    with _connect() as conn:
        if completed is None:
            rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE completed = ? ORDER BY id",
                (1 if completed else 0,),
            ).fetchall()
        return [_row_to_dict(r) for r in rows]
```

### `app/main.py`

Find `list_tasks` and replace it with:

```python
@app.get("/tasks", response_model=list[Task])
def list_tasks(completed: Optional[bool] = None) -> list[dict]:
    return db.get_all_tasks(completed=completed)
```

That's it — the route was already accepting the query param, it just wasn't
threading it through to the database layer.

## Verify this step manually

```powershell
pytest -q
```
Expected: `11 passed`.

```powershell
uvicorn app.main:app --reload
```
In a second terminal:
```powershell
curl -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"a\"}"
curl -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"b\"}"
curl -X POST http://127.0.0.1:8000/tasks/1/complete
curl "http://127.0.0.1:8000/tasks?completed=true"   # only task "a"
curl "http://127.0.0.1:8000/tasks?completed=false"  # only task "b"
```
Stop the server (`Ctrl+C`) when done.

Next: [08-Verify-Everything-Works.md](08-Verify-Everything-Works.md)
