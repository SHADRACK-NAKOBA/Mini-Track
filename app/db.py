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
