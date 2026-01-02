"""
Task model for the todo application.

Represents a single todo item with title, description, and completion status.
"""

from dataclasses import dataclass


@dataclass
class Task:
    """
    Represents a todo task.

    Attributes:
        id: Unique identifier (auto-generated, sequential starting from 1)
        title: Short description of the task (required, non-empty)
        description: Optional detailed information about the task
        is_complete: Completion status (True = complete, False = incomplete)
    """
    id: int
    title: str
    description: str = ""
    is_complete: bool = False

    def __str__(self) -> str:
        """String representation of the task."""
        status = "Complete" if self.is_complete else "Incomplete"
        desc_preview = f" - {self.description[:30]}..." if len(self.description) > 30 else f" - {self.description}" if self.description else ""
        return f"Task #{self.id}: {self.title}{desc_preview} [{status}]"
