import sqlite3
import os
from datetime import datetime

# Default database path as per spec, though it should ideally be handled via env var
DEFAULT_DB_PATH = "projects/scratchpad/todos.db"

def get_db_path(env_var_name="TODO_DB_PATH") -> str:
    """Reads the database path from environment variable or returns default."""
    # Default path is relative to the script location
    default_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "todos.db"))
    
    # Check environment variable first
    if os.environ.get(env_var_name):
        return os.environ[env_var_name]
    return default_path

def init_db(db_path: str = None) -> None:
    """Initializes the SQLite database and creates the todos table if it doesn't exist."""
    if db_path is None:
        db_path = get_db_path()
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, completed INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS todos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        completed INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    )
    ''')
    conn.commit()
    conn.close()

def add_todo(title: str, db_path: str = None) -> dict:
    """Adds a new todo item to the database and returns its representation."""
    if db_path is None:
        db_path = get_db_path()
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    
    cursor.execute(
        "INSERT INTO todos (title, completed, created_at) VALUES (?, 0, ?)",
        (title, now)
    )
    conn.commit()
    conn.close()
    
    # Retrieve the newly added item to return it
    return {"id": cursor.lastrowid, "title": title, "completed": False, "created_at": now}

def list_todos(completed: bool = None, db_path: str = None) -> list[dict]:
    """Lists todos, optionally filtered by completion status."""
    if db_path is None:
        db_path = get_db_path()
        
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row # Allows accessing columns by name
    cursor = conn.cursor()
    
    if completed is not None:
        cursor.execute("SELECT * FROM todos WHERE completed = ?", (1 if completed else 0,))
    else:
        cursor.execute("SELECT * FROM todos")
        
    rows = cursor.fetchall()
    conn.close()
    
    # Convert sqlite3.Row objects to standard dicts
    result = []
    for row in rows:
        item = dict(row)
        item["completed"] = bool(item["completed"])
        result.append(item)
    return result

def get_todo(todo_id: int, db_path: str = None) -> dict | None:
    """Retrieves a single todo item by its ID."""
    if db_path is None:
        db_path = get_db_path()
        
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None

def toggle_todo(todo_id: int, db_path: str = None) -> dict | None:
    """Toggles the completion status of a todo item."""
    if db_path is None:
        db_path = get_db_path()
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Fetch current state to determine new state and return it
    cursor.execute("SELECT title, completed FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return None
        
    current_completed = row[1]
    new_completed = 1 - current_completed
    
    cursor.execute(
        "UPDATE todos SET completed = ? WHERE id = ?",
        (new_completed, todo_id)
    )
    conn.commit()
    conn.close()
    
    # Return the updated object structure
    return {"id": todo_id, "title": row[0], "completed": bool(new_completed)}

def delete_todo(todo_id: int, db_path: str = None) -> bool:
    """Deletes a todo item by its ID."""
    if db_path is None:
        db_path = get_db_path()
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    count = cursor.rowcount
    conn.commit()
    conn.close()
    
    return count > 0

# Example usage (not part of the library interface, but useful for testing)
if __name__ == '__main__':
    # Setup and test flow
    db_path = "test.db"
    init_db(db_path)
    
    # Add
    new_todo = add_todo("Buy groceries", db_path)
    print(f"Added: {new_todo}")
    
    # List all
    all_todos = list_todos(db_path)
    print(f"All: {all_todos}")
    
    # Toggle
    if all_todos:
        todo_id = all_todos[0]['id']
        toggled = toggle_todo(todo_id, db_path)
        print(f"Toggled: {toggled}")
        
    # Delete
    # delete_todo(todo_id, db_path)
    # print("Deleted.")
