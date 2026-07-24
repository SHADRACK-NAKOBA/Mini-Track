"""
MiniTrack — a minimalist team task tracker (FastAPI + SQLite).

This is the Day 3 practice repository for K21 Academy Course 2606.

Run it:
    pip install -r requirements.txt
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/docs
"""
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator

from app import db

app = FastAPI(
    title="MiniTrack",
    description="A minimalist team task tracker — K21 Academy Day 3 practice repo.",
    version="0.1.0",
)


# --------------------------------------------------------------------------
# Schemas
# --------------------------------------------------------------------------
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


class Task(TaskIn):
    id: int
    completed: bool = False


# --------------------------------------------------------------------------
# Lifecycle
# --------------------------------------------------------------------------
@app.on_event("startup")
def _startup() -> None:
    db.init_db()


# --------------------------------------------------------------------------
# Routes
# --------------------------------------------------------------------------
@app.get("/health")
def health() -> dict:
    """Liveness probe. Handy as a first 'is it wired up?' check in the lab."""
    return {"status": "ok"}


@app.get("/tasks", response_model=list[Task])
def list_tasks(completed: Optional[bool] = None) -> list[dict]:
    return db.get_all_tasks(completed=completed)


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int) -> dict:
    task = db.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(payload: TaskIn) -> dict:
    return db.create_task(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
    )


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, payload: TaskIn) -> dict:
    task = db.update_task(
        task_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
    )
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/tasks/{task_id}/complete", response_model=Task)
def complete_task(task_id: int) -> dict:
    task = db.set_completed(task_id, True)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int) -> None:
    if not db.delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
