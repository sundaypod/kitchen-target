import argparse
import sys
from todo_db import init_db, add_todo, list_todos, toggle_todo, delete_todo

def main():
    parser = argparse.ArgumentParser(description="Todo List Manager CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # --- Add command ---
    parser_add = subparsers.add_parser("add", help="Add a new todo")
    parser_add.add_argument("title", type=str, help="The title of the todo item")

    # --- List command ---
    parser_list = subparsers.add_parser("list", help="List all todos")
    parser_list.add_argument("-a", "--all", action="store_true", help="Show all todos (completed and active)")

    # --- Toggle command ---
    parser_toggle = subparsers.add_parser("toggle", help="Toggle completion status of a todo")
    parser_toggle.add_argument("id", type=int, help="ID of the todo to toggle")

    # --- Delete command ---
    parser_delete = subparsers.add_parser("delete", help="Delete a todo by ID")
    parser_delete.add_argument("id", type=int, help="ID of the todo to delete")

    args = parser.parse_args()

    # Initialize DB connection (this ensures the DB path is resolved)
    # In a real app, this might be done once, but for CLI execution flow, it's safer here.
    # We assume init_db handles the path resolution based on environment variables.
    try:
        init_db()
    except Exception as e:
        print(f"Error initializing database: {e}", file=sys.stderr)
        sys.exit(1)


    try:
        if args.command == "add":
            # Add todo and print success message
            new_todo = add_todo(args.title)
            print(f"Added Todo: ID={new_todo['id']}, Title='{new_todo['title']}', Completed={new_todo['completed']}")

        elif args.command == "list":
            # List todos
            if args.all:
                todos = list_todos()
            else:
                # Default behavior: list active todos (assuming list_todos filters by default)
                todos = list_todos(completed=False) 
            
            if not todos:
                print("No todos found.")
            else:
                for todo in todos:
                    status = "✓" if todo["completed"] else " "
                    print(f"[{todo['id']}] {status} {todo['title']} (Created: {todo['created_at'][:10]})")

        elif args.command == "toggle":
            # Toggle todo
            updated_todo = toggle_todo(args.id)
            if updated_todo:
                status = "✓" if updated_todo["completed"] else " "
                print(f"Toggled Todo ID {args.id}. New status: {status} {updated_todo['title']}")
            else:
                print(f"Error: Todo with ID {args.id} not found.", file=sys.stderr)
                sys.exit(1)

        elif args.command == "delete":
            # Delete todo
            success = delete_todo(args.id)
            if success:
                print(f"Successfully deleted Todo ID {args.id}.")
            else:
                print(f"Error: Todo with ID {args.id} not found.", file=sys.stderr)
                sys.exit(1)

    except Exception as e:
        print(f"An unexpected error occurred: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
