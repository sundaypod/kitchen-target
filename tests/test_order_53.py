import os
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

    assert len(todo_db.list_todos(completed=True)) == 1
    assert len(todo_db.list_todos(completed=False)) == 0

    assert todo_db.delete_todo(1) is True
    assert todo_db.delete_todo(1) is False
    assert todo_db.list_todos() == []


def test_web_api_and_ui(tmp_path, monkeypatch):
    db_file = tmp_path / "test_web.sqlite"
    monkeypatch.setenv("TODO_DB_PATH", str(db_file))

    import todo_app
    import todo_db

    todo_db.init_db()
    client = TestClient(todo_app.app)

    # HTML UI
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers.get("content-type", "")
    assert "Todo" in res.text

    # Create
    res = client.post("/api/todos", json={"title": "Write tests"})
    assert res.status_code == 201
    data = res.json()
    assert data["title"] == "Write tests"
    assert data["completed"] is False
    todo_id = data["id"]

    # List
    res = client.get("/api/todos")
    assert res.status_code == 200
    assert len(res.json()) == 1

    # Toggle
    res = client.patch(f"/api/todos/{todo_id}/toggle")
    assert res.status_code == 200
    assert res.json()["completed"] is True

    # Delete
    res = client.delete(f"/api/todos/{todo_id}")
    assert res.status_code == 200

    # 404s
    assert client.patch(f"/api/todos/{todo_id}/toggle").status_code == 404
    assert client.delete(f"/api/todos/{todo_id}").status_code == 404


def test_cli_workflow(tmp_path):
    cli_path = PROJECT_DIR / "todo_cli.py"
    db_file = tmp_path / "test_cli.sqlite"

    def run_cli(*args):
        return subprocess.run(
            [sys.executable, str(cli_path), "--db", str(db_file), *args],
            cwd=str(PROJECT_DIR),
            capture_output=True,
            text=True,
            check=True,
        )

    add_res = run_cli("add", "Walk the dog")
    assert "Walk the dog" in add_res.stdout

    list_res = run_cli("list")
    assert "Walk the dog" in list_res.stdout

    toggle_res = run_cli("toggle", "1")
    assert "1" in toggle_res.stdout

    done_res = run_cli("list", "--done")
    assert "Walk the dog" in done_res.stdout

    del_res = run_cli("delete", "1")
    assert "1" in del_res.stdout
