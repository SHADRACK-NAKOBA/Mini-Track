# 5. Gap #2 — Validate task input

**Goal:** `POST /tasks` (and `PATCH /tasks/{id}`, which reuses the same
schema) must reject a blank/whitespace-only title and any `priority` value
outside `low`, `medium`, `high`, both with HTTP `422`.

## Option A — Use Claude Code (PIRV loop)

In `claude`, paste:
> In `app/main.py`, tighten the `TaskIn` Pydantic model so that: (1) `title`
> rejects blank or whitespace-only strings, and (2) `priority` only accepts
> `"low"`, `"medium"`, or `"high"`. Use idiomatic Pydantic v2 (a
> `Literal` type and a `field_validator`). Keep everything else unchanged.

Review and approve the diff, then re-run the server and check `/docs` — the
`priority` field in the schema should now show as a dropdown/enum instead of
a free-text field.

## Option B — Write it by hand

Open `app/main.py`. Find the `TaskIn` class and replace it with:

```python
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
```

Two things changed from the original:
- `priority: str` became `priority: Literal["low", "medium", "high"]` — any
  other value now fails Pydantic validation automatically with a `422`.
- A `field_validator` strips whitespace from `title` and raises if the
  result is empty — also surfaced by FastAPI as a `422`.

Make sure your imports at the top of `app/main.py` include `Literal` from
`typing` and `field_validator` from `pydantic`:
```python
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator
```

## Verify this step manually

```powershell
uvicorn app.main:app --reload
```
In a second terminal:
```powershell
# blank title -> expect 422
curl -i -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"   \"}"

# bad priority -> expect 422
curl -i -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"ok\", \"priority\": \"asap\"}"

# valid task -> expect 201
curl -i -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"ok\", \"priority\": \"high\"}"
```
Stop the server (`Ctrl+C`) when done.

Next: [06-Implement-Gap3-Tests.md](06-Implement-Gap3-Tests.md)
