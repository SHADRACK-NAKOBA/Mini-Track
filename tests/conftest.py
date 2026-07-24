import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_repository
from app.core.config import Settings, get_settings
from app.data.task_repository import TaskRepository
from app.main import app

TEST_API_KEY = "test-key"


@pytest.fixture
def repository(tmp_path):
    """A TaskRepository backed by a throwaway sqlite file, isolated per test."""
    repo = TaskRepository(tmp_path / "test.db")
    repo.init()
    return repo


@pytest.fixture
def client(repository):
    """Authenticated TestClient wired to the isolated repository."""
    app.dependency_overrides[get_repository] = lambda: repository
    app.dependency_overrides[get_settings] = lambda: Settings(api_keys=frozenset({TEST_API_KEY}))
    with TestClient(app, headers={"X-API-Key": TEST_API_KEY}) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def unauthenticated_client(repository):
    """Same wiring as `client`, but without the X-API-Key header."""
    app.dependency_overrides[get_repository] = lambda: repository
    app.dependency_overrides[get_settings] = lambda: Settings(api_keys=frozenset({TEST_API_KEY}))
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
