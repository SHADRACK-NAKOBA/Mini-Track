"""The only class that touches SQLite for tasks."""
import sqlite3
from pathlib import Path
from typing import Optional

from app.data.connection import DEFAULT_DB_PATH, connect, init_db


def _row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "priority": row["priority"],
        "completed": bool(row["completed"]),
    }


class TaskRepository:
    def __init__(self, db_path: Path = DEFAULT_DB_PATH):
        self.db_path = db_path

    def init(self) -> None:
        init_db(self.db_path)

    def get_all(self, completed: Optional[bool] = None) -> list[dict]:
        with connect(self.db_path) as conn:
            if completed is None:
                rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM tasks WHERE completed = ? ORDER BY id",
                    (1 if completed else 0,),
                ).fetchall()
            return [_row_to_dict(r) for r in rows]

    def get(self, task_id: int) -> Optional[dict]:
        with connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
            return _row_to_dict(row) if row else None

    def create(self, title: str, description: Optional[str], priority: str) -> dict:
        with connect(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO tasks (title, description, priority) VALUES (?, ?, ?)",
                (title, description, priority),
            )
            conn.commit()
            new_id = cur.lastrowid
        return self.get(new_id)  # type: ignore[return-value]

    def update(
        self, task_id: int, title: str, description: Optional[str], priority: str
    ) -> Optional[dict]:
        if self.get(task_id) is None:
            return None
        with connect(self.db_path) as conn:
            conn.execute(
                "UPDATE tasks SET title = ?, description = ?, priority = ? WHERE id = ?",
                (title, description, priority, task_id),
            )
            conn.commit()
        return self.get(task_id)

    def set_completed(self, task_id: int, completed: bool) -> Optional[dict]:
        if self.get(task_id) is None:
            return None
        with connect(self.db_path) as conn:
            conn.execute(
                "UPDATE tasks SET completed = ? WHERE id = ?",
                (1 if completed else 0, task_id),
            )
            conn.commit()
        return self.get(task_id)

    def delete(self, task_id: int) -> bool:
        with connect(self.db_path) as conn:
            cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
            return cur.rowcount > 0
