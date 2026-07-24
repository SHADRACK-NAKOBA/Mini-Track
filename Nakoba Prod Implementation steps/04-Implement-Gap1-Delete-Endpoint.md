# 4. Gap #1 — Add `DELETE /tasks/{id}`

**Goal:** deleting a task that exists returns `204`; deleting one that
doesn't exist returns `404`.

## Option A — Use Claude Code (PIRV loop)

1. In VS Code's terminal, launch Claude Code:
   ```powershell
   claude
   ```
2. Paste this prompt:
   > Add a `DELETE /tasks/{task_id}` endpoint to `app/main.py` and a matching
   > `db.delete_task(task_id)` function in `app/db.py`, following the
   > conventions in CLAUDE.md. Return 204 on success and raise
   > `HTTPException(404)` if the task doesn't exist. Don't add a test yet —
   > I'll do that in a later step.
3. Review the diff Claude proposes, then approve it.
4. Confirm the app still starts: `uvicorn app.main:app --reload`, and check
   `/docs` shows the new `DELETE` route.

## Option B — Write it by hand

### `app/db.py`

Open `app/db.py`. At the bottom of the file, add:

```python
def delete_task(task_id: int) -> bool:
    with _connect() as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        return cur.rowcount > 0
```

This returns `True` if a row was actually deleted, `False` if no task had
that ID — the route uses that to decide between `204` and `404`.

### `app/main.py`

Open `app/main.py`. At the very end of the file, add:

```python
@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int) -> None:
    if not db.delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
```

Note there's no `return` needed — FastAPI sends an empty `204 No Content`
body automatically for a function that returns `None`.

## Verify this step manually

```powershell
uvicorn app.main:app --reload
```
In a second terminal:
```powershell
# create a task, capture its id from the JSON response
curl -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"temp\"}"

# delete it (replace 1 with the id you got back)
curl -i -X DELETE http://127.0.0.1:8000/tasks/1
# expect: HTTP/1.1 204 No Content

# delete it again
curl -i -X DELETE http://127.0.0.1:8000/tasks/1
# expect: HTTP/1.1 404 Not Found
```
Stop the server (`Ctrl+C`) when done.

Next: [05-Implement-Gap2-Validation.md](05-Implement-Gap2-Validation.md)
