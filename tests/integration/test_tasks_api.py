from fastapi.testclient import TestClient

from app.api.deps import get_repository
from app.core.config import Settings, get_settings
from app.main import app


def test_create_task(client):
    resp = client.post("/tasks", json={"title": "Write docs", "priority": "high"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == "Write docs"
    assert body["priority"] == "high"
    assert body["completed"] is False
    assert "id" in body


def test_create_task_blank_title_rejected(client):
    resp = client.post("/tasks", json={"title": "   "})
    assert resp.status_code == 422


def test_create_task_invalid_priority_rejected(client):
    resp = client.post("/tasks", json={"title": "Ship it", "priority": "urgent!!"})
    assert resp.status_code == 422


def test_get_task_not_found(client):
    resp = client.get("/tasks/999")
    assert resp.status_code == 404


def test_get_task_found(client):
    created = client.post("/tasks", json={"title": "Read a book"}).json()
    resp = client.get(f"/tasks/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Read a book"


def test_list_tasks_filters_by_completed(client):
    done = client.post("/tasks", json={"title": "Done task"}).json()
    client.post(f"/tasks/{done['id']}/complete")
    client.post("/tasks", json={"title": "Open task"})

    only_completed = client.get("/tasks", params={"completed": True}).json()
    only_open = client.get("/tasks", params={"completed": False}).json()

    assert [t["title"] for t in only_completed] == ["Done task"]
    assert [t["title"] for t in only_open] == ["Open task"]


def test_update_task(client):
    created = client.post("/tasks", json={"title": "Old title"}).json()
    resp = client.patch(
        f"/tasks/{created['id']}",
        json={"title": "New title", "priority": "low"},
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "New title"
    assert resp.json()["priority"] == "low"


def test_complete_task(client):
    created = client.post("/tasks", json={"title": "Finish lab"}).json()
    resp = client.post(f"/tasks/{created['id']}/complete")
    assert resp.status_code == 200
    assert resp.json()["completed"] is True


def test_delete_task(client):
    created = client.post("/tasks", json={"title": "Temp task"}).json()
    resp = client.delete(f"/tasks/{created['id']}")
    assert resp.status_code == 204

    follow_up = client.get(f"/tasks/{created['id']}")
    assert follow_up.status_code == 404


def test_delete_task_not_found(client):
    resp = client.delete("/tasks/999")
    assert resp.status_code == 404


def test_missing_api_key_rejected(unauthenticated_client):
    resp = unauthenticated_client.get("/tasks")
    assert resp.status_code == 401


def test_invalid_api_key_rejected(repository):
    app.dependency_overrides[get_repository] = lambda: repository
    app.dependency_overrides[get_settings] = lambda: Settings(api_keys=frozenset({"real-key"}))
    try:
        with TestClient(app, headers={"X-API-Key": "wrong-key"}) as bad_client:
            resp = bad_client.get("/tasks")
    finally:
        app.dependency_overrides.clear()
    assert resp.status_code == 401
