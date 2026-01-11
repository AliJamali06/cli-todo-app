"""
Task repository with JSON file persistence.

Manages task persistence using a JSON file for storage between runs.
"""

import json
import os
from pathlib import Path
from typing import Dict, List
from ..models.task import Task


def get_default_storage_path() -> Path:
    """Get the default path for storing tasks."""
    # Use user's home directory for persistent storage
    home = Path.home()
    storage_dir = home / ".todo-cli"
    storage_dir.mkdir(exist_ok=True)
    return storage_dir / "tasks.json"


class TaskRepository:
    """
    Repository for managing tasks with JSON file persistence.

    Uses a dictionary for O(1) lookup, update, and delete operations.
    Automatically saves to and loads from a JSON file.
    IDs are generated sequentially starting from 1.
    """

    def __init__(self, storage_path: Path = None):
        """Initialize the repository, loading existing tasks from file."""
        self._storage_path = storage_path or get_default_storage_path()
        self._tasks: Dict[int, Task] = {}
        self._next_id: int = 1
        self._load()

    def _load(self) -> None:
        """Load tasks from JSON file if it exists."""
        if not self._storage_path.exists():
            return

        try:
            with open(self._storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            for task_data in data.get("tasks", []):
                task = Task(
                    id=task_data["id"],
                    title=task_data["title"],
                    description=task_data.get("description", ""),
                    is_complete=task_data.get("is_complete", False)
                )
                self._tasks[task.id] = task

            self._next_id = data.get("next_id", 1)
        except (json.JSONDecodeError, KeyError):
            # If file is corrupted, start fresh
            self._tasks = {}
            self._next_id = 1

    def _save(self) -> None:
        """Save tasks to JSON file."""
        data = {
            "next_id": self._next_id,
            "tasks": [
                {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "is_complete": task.is_complete
                }
                for task in self._tasks.values()
            ]
        }

        with open(self._storage_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def create(self, title: str, description: str = "", is_complete: bool = False) -> Task:
        """
        Create a new task and store it.

        Args:
            title: Task title (required)
            description: Task description (optional, defaults to empty string)
            is_complete: Completion status (optional, defaults to False)

        Returns:
            The newly created Task object with auto-generated ID
        """
        task_id = self._next_id
        self._next_id += 1

        task = Task(
            id=task_id,
            title=title,
            description=description,
            is_complete=is_complete
        )
        self._tasks[task_id] = task
        self._save()
        return task

    def read_all(self) -> List[Task]:
        """
        Retrieve all tasks.

        Returns:
            List of all Task objects, ordered by ID
        """
        return sorted(self._tasks.values(), key=lambda t: t.id)

    def read_by_id(self, task_id: int) -> Task:
        """
        Retrieve a specific task by ID.

        Args:
            task_id: The ID of the task to retrieve

        Returns:
            The Task object

        Raises:
            KeyError: If task with given ID does not exist
        """
        if task_id not in self._tasks:
            raise KeyError(f"Task #{task_id} not found")
        return self._tasks[task_id]

    def update(self, task_id: int, title: str = None, description: str = None, is_complete: bool = None) -> Task:
        """
        Update an existing task.

        Args:
            task_id: The ID of the task to update
            title: New title (optional, None = no change)
            description: New description (optional, None = no change)
            is_complete: New completion status (optional, None = no change)

        Returns:
            The updated Task object

        Raises:
            KeyError: If task with given ID does not exist
        """
        task = self.read_by_id(task_id)  # Will raise KeyError if not found

        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if is_complete is not None:
            task.is_complete = is_complete

        self._save()
        return task

    def delete(self, task_id: int) -> None:
        """
        Delete a task.

        Args:
            task_id: The ID of the task to delete

        Raises:
            KeyError: If task with given ID does not exist
        """
        if task_id not in self._tasks:
            raise KeyError(f"Task #{task_id} not found")
        del self._tasks[task_id]
        self._save()

    def count(self) -> int:
        """
        Get the total number of tasks.

        Returns:
            Number of tasks in storage
        """
        return len(self._tasks)
