"""Dependency wiring for routers: repository -> service."""
from fastapi import Depends

from app.data.task_repository import TaskRepository
from app.services.task_service import TaskService

_default_repository = TaskRepository()


def get_repository() -> TaskRepository:
    return _default_repository


def get_service(repository: TaskRepository = Depends(get_repository)) -> TaskService:
    return TaskService(repository)
