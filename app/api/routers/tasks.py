from typing import Optional

from fastapi import APIRouter, Depends

from app.api.deps import get_service
from app.core.errors import raise_not_found
from app.core.security import require_api_key
from app.schemas.task import Task, TaskIn
from app.services.task_service import TaskService

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    dependencies=[Depends(require_api_key)],
)


@router.get("", response_model=list[Task])
def list_tasks(
    completed: Optional[bool] = None,
    service: TaskService = Depends(get_service),
) -> list[dict]:
    return service.list_tasks(completed=completed)


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: int, service: TaskService = Depends(get_service)) -> dict:
    task = service.get_task(task_id)
    if task is None:
        raise_not_found()
    return task


@router.post("", response_model=Task, status_code=201)
def create_task(payload: TaskIn, service: TaskService = Depends(get_service)) -> dict:
    return service.create_task(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
    )


@router.patch("/{task_id}", response_model=Task)
def update_task(
    task_id: int, payload: TaskIn, service: TaskService = Depends(get_service)
) -> dict:
    task = service.update_task(
        task_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
    )
    if task is None:
        raise_not_found()
    return task


@router.post("/{task_id}/complete", response_model=Task)
def complete_task(task_id: int, service: TaskService = Depends(get_service)) -> dict:
    task = service.complete_task(task_id)
    if task is None:
        raise_not_found()
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, service: TaskService = Depends(get_service)) -> None:
    if not service.delete_task(task_id):
        raise_not_found()
