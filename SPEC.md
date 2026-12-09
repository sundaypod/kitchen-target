# FastAPI + SQLite Todo CLI & Web App

## Deliverables (under `projects/scratchpad/`)
1. `projects/scratchpad/todo_db.py`: SQLite persistence layer using `sqlite3`.
   - `get_db_path()` reads `TODO_DB_PATH` env var or defaults to `projects/scratchpad/todos.db`.
   - `init_db(db_path=None)`: creates `todos` table (`id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, completed INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL`).
   - `add_todo(title, db_path=None) -> dict`
   - `list_todos(completed=None, db_path=None) -> list[dict]`
   - `get_todo(todo_id, db_path=None) -> dict | None`
   - `toggle_todo(todo_id, db_path=None) -> dict | None`
   - `delete_todo(todo_id, db_path=None) -> bool`
2. `projects/scratchpad/todo_app.py`: FastAPI application (`app = FastAPI(...)`).
   - `GET /`: returns `HTMLResponse` with an interactive Todo web UI.
   - `GET /api/todos`: returns JSON list of todos (supports optional `?completed=true|false`).
   - `POST /api/todos`: accepts `{"title": str}`, returns 201 JSON of created todo (422 on empty/missing title).
   - `PATCH /api/todos/{todo_id}/toggle`: toggles `completed` boolean, returns 200 JSON or 404.
   - `DELETE /api/todos/{todo_id}`: deletes todo, returns 200 JSON `{"deleted": True}` or 404.
3. `projects/scratchpad/todo_cli.py`: CLI script using `argparse`.
   - Supports `--db <path>` global option.
   - Subcommands: `add <title>`, `list [--pending|--done]`, `toggle <id>`, `delete <id>`.