import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

PROJECT_DIR = Path(__file__).resolve().parent.parent / "projects" / "scratchpad"


def test_db_crud(tmp_path, monkeypatch):
    db_file = tmp_path / "test_db.sqlite"
    monkeypatch.setenv("TODO_DB_PATH", str(db_file))

    import todo_db

    todo_db.init_db()
    created = todo_db.add_todo("Buy milk")
    assert created["id"] == 1
    assert created["title"] == "Buy milk"
    assert created["completed"] is False

    items = todo_db.list_todos()
    assert len(items) == 1

    toggled = todo_db.toggle_todo(1)
    assert toggled is not None
    assert toggled["completed"] is True

    assert todo_db.delete_todo(1) is True
    assert todo_db.list_todos() == []


def test_fastapi_app(tmp_path, monkeypatch):
    db_file = tmp_path / "test_app.sqlite"
    monkeypatch.setenv("TODO_DB_PATH", str(db_file))

    import todo_db
    import todo_app

    todo_db.init_db()
    client = TestClient(todo_app.app)

    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers.get("content-type", "")

    resp = client.post("/todos", json={"title": "Write tests"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Write tests"
    todo_id = data["id"]

    resp = client.get("/todos")
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    resp = client.patch(f"/todos/{todo_id}/toggle")
    assert resp.status_code == 200
    assert resp.json()["completed"] is True

    resp = client.delete(f"/todos/{todo_id}")
    assert resp.status_code == 200
    assert client.get("/todos").json() == []


def test_cli_workflow(tmp_path, monkeypatch):
    db_file = tmp_path / "test_cli.sqlite"
    env = {"TODO_DB_PATH": str(db_file), "PATH": "/usr/local/bin:/usr/bin:/bin"}
    cli_path = str(PROJECT_DIR / "todo_cli.py")

    res = subprocess.run([sys.executable, cli_path, "add", "Walk dog"], env=env, capture_output=True, text=True)
    assert res.returncode == 0, res.stderr

    res = subprocess.run([sys.executable, cli_path, "list"], env=env, capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    assert "Walk dog" in res.stdout

    res = subprocess.run([sys.executable, cli_path, "toggle", "1"], env=env, capture_output=True, text=True)
    assert res.returncode == 0, res.stderr

    res = subprocess.run([sys.executable, cli_path, "delete", "1"], env=env, capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
