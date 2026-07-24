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
