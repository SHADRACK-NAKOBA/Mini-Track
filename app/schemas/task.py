"""Pydantic request/response models for tasks."""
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


class TaskUpdate(TaskIn):
    pass


class Task(TaskIn):
    id: int
    completed: bool = False
