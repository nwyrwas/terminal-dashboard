import json
import os
from rich.panel import Panel
from rich.text import Text


def get_todo_file_path() -> str:
    """Get path to todo data file."""
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), "todos.json")


def load_todos() -> list[dict]:
    """Load todos from file."""
    try:
        with open(get_todo_file_path(), "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_todos(todos: list[dict]) -> None:
    """Save todos to file."""
    with open(get_todo_file_path(), "w") as f:
        json.dump(todos, f, indent=2)


def add_todo(task: str) -> None:
    """Add a new todo item."""
    todos = load_todos()
    todos.append({"task": task, "done": False})
    save_todos(todos)


def toggle_todo(index: int) -> None:
    """Toggle a todo item's completion status."""
    todos = load_todos()
    if 0 <= index < len(todos):
        todos[index]["done"] = not todos[index]["done"]
        save_todos(todos)


def remove_todo(index: int) -> None:
    """Remove a todo item."""
    todos = load_todos()
    if 0 <= index < len(todos):
        todos.pop(index)
        save_todos(todos)


def get_todo_panel() -> Panel:
    """Generate todo list panel."""
    content = Text()
    todos = load_todos()

    if not todos:
        content.append("No tasks yet\n\n", style="dim italic")
        content.append("Add tasks to todos.json:\n", style="dim")
        content.append('[{"task": "...", "done": false}]', style="dim")
        return Panel(content, title="[bold]Todo List[/]", border_style="magenta")

    # Count stats
    total = len(todos)
    done = sum(1 for t in todos if t.get("done", False))

    content.append(f"Progress: {done}/{total}\n\n", style="cyan")

    # Show todos (limit to 8)
    for i, todo in enumerate(todos[:8]):
        task = todo.get("task", "")
        is_done = todo.get("done", False)

        if is_done:
            content.append("  ✓ ", style="green")
            content.append(f"{task}\n", style="dim strike")
        else:
            content.append("  ○ ", style="yellow")
            # Truncate long tasks
            if len(task) > 30:
                task = task[:27] + "..."
            content.append(f"{task}\n", style="white")

    if len(todos) > 8:
        remaining = len(todos) - 8
        content.append(f"\n  +{remaining} more...", style="dim")

    return Panel(content, title="[bold]Todo List[/]", border_style="magenta")
