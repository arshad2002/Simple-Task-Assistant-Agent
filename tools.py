import json
from pathlib import Path
from langchain_core.tools import tool

TASKS_FILE = Path("tasks.json")


def _load_tasks() -> list[str]:
    """Load tasks from the JSON file, returning an empty list if it doesn't exist."""
    if not TASKS_FILE.exists():
        return []
    try:
        data = json.loads(TASKS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def _save_tasks(tasks: list[str]) -> None:
    """Save the task list to the JSON file."""
    TASKS_FILE.write_text(json.dumps(tasks, indent=2), encoding="utf-8")


@tool
def add_task(title: str) -> str:
    """Add a short task or note to the task list and confirm it was saved."""
    cleaned = title.strip()
    if not cleaned:
        return "Cannot add an empty task."

    tasks = _load_tasks()
    tasks.append(cleaned)
    _save_tasks(tasks)
    return f"Task saved: '{cleaned}' (Total tasks: {len(tasks)})"


@tool
def list_tasks() -> str:
    """Return the current list of tasks/notes, or a message if the list is empty."""
    tasks = _load_tasks()
    if not tasks:
        return "Your task list is currently empty."

    formatted = "\n".join(f"{i}. {task}" for i, task in enumerate(tasks, start=1))
    return f"Current tasks:\n{formatted}"

@tool
def delete_task(identifier: str) -> str:
    """Delete a task by its 1-based task number (e.g., '1') or its exact title."""
    tasks = _load_tasks()
    if not tasks:
        return "Your task list is currently empty. Nothing to delete."

    cleaned = identifier.strip()
    if not cleaned:
        return "Please provide a task number or title to delete."

    # Delete by 1-based task number
    if cleaned.isdigit():
        index = int(cleaned) - 1
        if 0 <= index < len(tasks):
            removed = tasks.pop(index)
            _save_tasks(tasks)
            return f"Deleted task #{cleaned}: '{removed}' (Remaining tasks: {len(tasks)})"
        return f"Task #{cleaned} does not exist. You currently have {len(tasks)} task(s)."

    # Delete by case-insensitive title match
    for i, task in enumerate(tasks):
        if task.lower() == cleaned.lower():
            removed = tasks.pop(i)
            _save_tasks(tasks)
            return f"Deleted task: '{removed}' (Remaining tasks: {len(tasks)})"

    return f"No task matching '{cleaned}' was found."


TOOLS = [add_task, list_tasks, delete_task]
TOOLS_BY_NAME = {t.name: t for t in TOOLS}
