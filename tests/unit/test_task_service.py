from app.services.task_service import TaskService
from tests.unit.fakes import FakeTaskRepository


def _service() -> TaskService:
    return TaskService(FakeTaskRepository())


def test_create_and_get_task():
    service = _service()
    created = service.create_task("Write docs", None, "high")
    assert service.get_task(created["id"]) == created


def test_get_missing_task_returns_none():
    assert _service().get_task(999) is None


def test_list_tasks_filters_by_completed():
    service = _service()
    done = service.create_task("Done task", None, "medium")
    service.complete_task(done["id"])
    service.create_task("Open task", None, "medium")

    assert [t["title"] for t in service.list_tasks(completed=True)] == ["Done task"]
    assert [t["title"] for t in service.list_tasks(completed=False)] == ["Open task"]


def test_update_missing_task_returns_none():
    assert _service().update_task(999, "x", None, "low") is None


def test_delete_task():
    service = _service()
    created = service.create_task("Temp", None, "low")
    assert service.delete_task(created["id"]) is True
    assert service.get_task(created["id"]) is None


def test_delete_missing_task_returns_false():
    assert _service().delete_task(999) is False
