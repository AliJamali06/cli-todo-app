"""
Output formatting utilities for the CLI.

Handles formatting of task lists and messages for terminal display.
"""

from typing import List
from ..models.task import Task


def format_task_list(tasks: List[Task]) -> str:
    """
    Format a list of tasks as a readable table.

    Args:
        tasks: List of Task objects to format

    Returns:
        Formatted table string ready for display
    """
    if not tasks:
        return "No tasks found. Add one with: todo add \"Task title\""

    # Calculate column widths
    id_width = max(len("ID"), max(len(str(t.id)) for t in tasks))
    title_width = max(len("Title"), max(len(t.title) for t in tasks), 20)
    desc_width = max(len("Description"), max(len(t.description) for t in tasks) if any(t.description for t in tasks) else 0, 15)
    status_width = len("Incomplete")  # Longest status text

    # Build header
    header = f"{'ID':<{id_width}} | {'Title':<{title_width}} | {'Description':<{desc_width}} | {'Status':<{status_width}}"
    separator = "-" * len(header)

    # Build rows
    rows = []
    for task in tasks:
        status = "✓ Complete" if task.is_complete else "Incomplete"
        # Truncate long descriptions for table display
        desc_display = task.description[:desc_width] if len(task.description) <= desc_width else task.description[:desc_width-3] + "..."

        row = f"{task.id:<{id_width}} | {task.title:<{title_width}} | {desc_display:<{desc_width}} | {status:<{status_width}}"
        rows.append(row)

    # Combine all parts
    table = [header, separator] + rows
    return "\n".join(table)


def format_success(message: str) -> str:
    """
    Format a success message.

    Args:
        message: Success message text

    Returns:
        Formatted success message
    """
    return f"✓ {message}"


def format_error(message: str) -> str:
    """
    Format an error message.

    Args:
        message: Error message text

    Returns:
        Formatted error message
    """
    return f"✗ {message}"


def format_task_details(task: Task) -> str:
    """
    Format detailed task information.

    Args:
        task: Task object to format

    Returns:
        Formatted task details
    """
    status = "Complete" if task.is_complete else "Incomplete"
    lines = [
        f"Task #{task.id}",
        f"  Title: {task.title}",
        f"  Description: {task.description or '(none)'}",
        f"  Status: {status}"
    ]
    return "\n".join(lines)
