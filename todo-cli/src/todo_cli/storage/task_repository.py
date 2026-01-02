"""
Task repository for in-memory storage.

Manages task persistence using a dictionary-based in-memory store.
"""

from typing import Dict, List
from ..models.task import Task


class TaskRepository:
    """
    Repository for managing tasks in-memory.

    Uses a dictionary to store tasks with O(1) lookup, update, and delete operations.
    IDs are generated sequentially starting from 1.
    """

    def __init__(self):
        """Initialize the repository with empty storage and ID counter."""
        self._tasks: Dict[int, Task] = {}
        self._next_id: int = 1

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

    def count(self) -> int:
        """
        Get the total number of tasks.

        Returns:
            Number of tasks in storage
        """
        return len(self._tasks)
