"""Regression guard for the deprecated app.db facade (kept for seed_data.py)."""
from app import db


def test_facade_create_get_delete(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "legacy.db")
    db.init_db()

    created = db.create_task("Legacy task", "via app.db", "medium")
    assert db.get_task(created["id"])["title"] == "Legacy task"

    updated = db.update_task(created["id"], "Renamed", None, "low")
    assert updated["title"] == "Renamed"

    completed = db.set_completed(created["id"], True)
    assert completed["completed"] is True

    assert db.delete_task(created["id"]) is True
    assert db.get_task(created["id"]) is None
