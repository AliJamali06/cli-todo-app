"""
Task service for business logic.

Handles validation and coordinates operations between CLI and repository.
"""

from typing import List
from ..models.task import Task
from ..storage.task_repository import TaskRepository


class TaskService:
    """
    Service layer for task operations.

    Implements business logic, validation, and orchestrates repository operations.
    """

    def __init__(self, repository: TaskRepository = None):
        """
        Initialize the task service.

        Args:
            repository: TaskRepository instance (optional, creates new if not provided)
        """
        self.repository = repository or TaskRepository()

    def add_task(self, title: str, description: str = "") -> Task:
        """
        Add a new task.

        Args:
            title: Task title (required, must be non-empty)
            description: Task description (optional)

        Returns:
            The newly created Task object

        Raises:
            ValueError: If title is empty or whitespace-only
        """
        # Validate title is non-empty (FR-007)
        if not title or not title.strip():
            raise ValueError("Title cannot be empty")

        # Sanitize inputs
        title = title.strip()
        description = description.strip() if description else ""

        return self.repository.create(title=title, description=description)

    def get_all_tasks(self) -> List[Task]:
        """
        Retrieve all tasks.

        Returns:
            List of all Task objects
        """
        return self.repository.read_all()

    def get_task(self, task_id: int) -> Task:
        """
        Retrieve a specific task by ID.

        Args:
            task_id: The ID of the task to retrieve

        Returns:
            The Task object

        Raises:
            KeyError: If task does not exist
        """
        return self.repository.read_by_id(task_id)

    def mark_complete(self, task_id: int) -> Task:
        """
        Mark a task as complete.

        Args:
            task_id: The ID of the task to mark complete

        Returns:
            The updated Task object

        Raises:
            KeyError: If task does not exist
        """
        return self.repository.update(task_id, is_complete=True)

    def mark_incomplete(self, task_id: int) -> Task:
        """
        Mark a task as incomplete.

        Args:
            task_id: The ID of the task to mark incomplete

        Returns:
            The updated Task object

        Raises:
            KeyError: If task does not exist
        """
        return self.repository.update(task_id, is_complete=False)

    def update_task(self, task_id: int, title: str = None, description: str = None) -> Task:
        """
        Update task details.

        Args:
            task_id: The ID of the task to update
            title: New title (optional, None = no change)
            description: New description (optional, None = no change)

        Returns:
            The updated Task object

        Raises:
            ValueError: If new title is empty or no fields provided for update
            KeyError: If task does not exist
        """
        # Validate at least one field is being updated
        if title is None and description is None:
            raise ValueError("At least one field (title or description) must be provided for update")

        # Validate and sanitize title if provided
        if title is not None:
            if not title or not title.strip():
                raise ValueError("Title cannot be empty")
            title = title.strip()

        # Sanitize description if provided
        if description is not None:
            description = description.strip()

        return self.repository.update(task_id, title=title, description=description)

    def delete_task(self, task_id: int) -> None:
        """
        Delete a task.

        Args:
            task_id: The ID of the task to delete

        Raises:
            KeyError: If task does not exist
        """
        self.repository.delete(task_id)

    def get_task_count(self) -> int:
        """
        Get the total number of tasks.

        Returns:
            Number of tasks
        """
        return self.repository.count()
