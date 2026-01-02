"""
Command handlers for the CLI.

Implements command logic for add, view, update, delete, and completion operations.
"""

import sys
from typing import Optional
from ..services.task_service import TaskService
from .formatter import format_task_list, format_success


def add_command(service: TaskService, title: str, description: str = "") -> None:
    """
    Handle the 'add' command.

    Args:
        service: TaskService instance
        title: Task title
        description: Task description (optional)
    """
    try:
        task = service.add_task(title, description)
        print(format_success(f"Task #{task.id} added successfully"))
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def view_command(service: TaskService) -> None:
    """
    Handle the 'view' command.

    Args:
        service: TaskService instance
    """
    tasks = service.get_all_tasks()
    print(format_task_list(tasks))


def complete_command(service: TaskService, task_id: int) -> None:
    """
    Handle the 'complete' command.

    Args:
        service: TaskService instance
        task_id: ID of task to mark complete
    """
    try:
        task = service.mark_complete(task_id)
        print(format_success(f"Task #{task.id} marked as complete"))
    except KeyError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def uncomplete_command(service: TaskService, task_id: int) -> None:
    """
    Handle the 'uncomplete' command.

    Args:
        service: TaskService instance
        task_id: ID of task to mark incomplete
    """
    try:
        task = service.mark_incomplete(task_id)
        print(format_success(f"Task #{task.id} marked as incomplete"))
    except KeyError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def update_command(service: TaskService, task_id: int, title: Optional[str] = None, description: Optional[str] = None) -> None:
    """
    Handle the 'update' command.

    Args:
        service: TaskService instance
        task_id: ID of task to update
        title: New title (optional)
        description: New description (optional)
    """
    try:
        task = service.update_task(task_id, title, description)
        print(format_success(f"Task #{task.id} updated successfully"))
    except (ValueError, KeyError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def delete_command(service: TaskService, task_id: int) -> None:
    """
    Handle the 'delete' command.

    Args:
        service: TaskService instance
        task_id: ID of task to delete
    """
    try:
        service.delete_task(task_id)
        print(format_success(f"Task #{task_id} deleted successfully"))
    except KeyError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
