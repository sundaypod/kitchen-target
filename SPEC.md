# Todo CLI & FastAPI Web App (projects/scratchpad/)

## Deliverables
1. `projects/scratchpad/todo_db.py`
   - Dynamically reads `TODO_DB_PATH` from `os.environ` (defaulting to `Path(__file__).resolve().parent / "todos.db"`) on each connection.
   - `init_db()`: creates `todos` table (`id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, completed INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL`).
   - `add_todo(title: str) -> dict`: inserts a todo and returns `{"id": int, "title": str, "completed": bool, "created_at": str}`.
   - `list_todos() -> list[dict]`: returns all todos ordered by `id` ascending.
   - `toggle_todo(todo_id: int) -> dict | None`: toggles `completed` and returns updated todo, or `None` if not found.
   - `delete_todo(todo_id: int) -> bool`: deletes todo by `id` and returns `True` if deleted, `False` otherwise.

2. `projects/scratchpad/todo_app.py`
   - FastAPI application instance `app`.
   - `GET /`: returns `text/html` web UI.
   - `GET /todos`: returns JSON list of todos.
   - `POST /todos`: accepts JSON `{"title": str}`, returns 201 and created todo dict.
   - `PATCH /todos/{todo_id}/toggle`: toggles todo completion, returns 200 and updated todo (404 if not found).
   - `DELETE /todos/{todo_id}`: deletes todo, returns 200 `{"deleted": True}` (404 if not found).

3. `projects/scratchpad/todo_cli.py`
   - CLI using `argparse` with subcommands: `add <title>`, `list`, `toggle <id>`, `delete <id>`.
   - Respects `TODO_DB_PATH` environment variable.
