import pytest
from pydantic import ValidationError

from app.schemas.task import TaskIn


def test_blank_title_rejected():
    with pytest.raises(ValidationError):
        TaskIn(title="   ")


def test_invalid_priority_rejected():
    with pytest.raises(ValidationError):
        TaskIn(title="Ship it", priority="urgent!!")


def test_valid_task_in():
    task = TaskIn(title="Write docs", priority="high")
    assert task.title == "Write docs"
    assert task.priority == "high"
    assert task.description is None
