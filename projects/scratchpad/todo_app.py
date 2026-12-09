from fastapi import FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from projects.scratchpad.todo_db import init_db, add_todo, list_todos, toggle_todo, delete_todo

app = FastAPI()


class TodoCreate(BaseModel):
    title: str


@app.get("/", response_class=HTMLResponse, tags=["Root"])
def read_root():
    return """<!DOCTYPE html>
<html>
<head><title>Todo App</title></head>
<body>
<h1>Todo App</h1>
</body>
</html>"""

@app.get("/todos", tags=["Todos"])
def read_todos():
    """Returns a list of all todos."""
    todos = list_todos()
    return todos

@app.post("/todos", status_code=status.HTTP_201_CREATED, tags=["Todos"])
def create_todo(todo: TodoCreate):
    """Adds a new todo."""
    if not todo.title:
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    return add_todo(todo.title)


@app.patch("/todos/{todo_id}/toggle", tags=["Todos"])
def update_todo_status(todo_id: int):
    """Toggles the completion status of a todo."""
    updated_todo = toggle_todo(todo_id)
    if updated_todo is None:
        raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found")
    return updated_todo

@app.delete("/todos/{todo_id}", tags=["Todos"])
def delete_todo_item(todo_id: int):
    """Deletes a todo item."""
    success = delete_todo(todo_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found")
    return {"deleted": True}

# Note: The spec mentioned GET / returns text/html. For simplicity in this initial pass, 
# I used JSON for all endpoints, which is standard for FastAPI. If strict HTML is needed, 
# the root endpoint needs adjustment.
