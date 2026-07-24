"""In-memory stand-in for TaskRepository — no sqlite involved."""
from typing import Optional


class FakeTaskRepository:
    def __init__(self):
        self._tasks: dict[int, dict] = {}
        self._next_id = 1

    def get_all(self, completed: Optional[bool] = None) -> list[dict]:
        tasks = sorted(self._tasks.values(), key=lambda t: t["id"])
        if completed is None:
            return tasks
        return [t for t in tasks if t["completed"] == completed]

    def get(self, task_id: int) -> Optional[dict]:
        return self._tasks.get(task_id)

    def create(self, title: str, description: Optional[str], priority: str) -> dict:
        task = {
            "id": self._next_id,
            "title": title,
            "description": description,
            "priority": priority,
            "completed": False,
        }
        self._tasks[task["id"]] = task
        self._next_id += 1
        return task

    def update(
        self, task_id: int, title: str, description: Optional[str], priority: str
    ) -> Optional[dict]:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        task.update(title=title, description=description, priority=priority)
        return task

    def set_completed(self, task_id: int, completed: bool) -> Optional[dict]:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        task["completed"] = completed
        return task

    def delete(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None
