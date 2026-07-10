"""In-memory task database with extensible design."""
from typing import Optional, Protocol
from app.models import Task


class DatabaseInterface(Protocol):
    """Protocol for database implementations. Supports future migration to persistent storage."""

    def create(self, task: Task) -> Task:
        ...

    def get_all(self) -> list[Task]:
        ...

    def get_by_id(self, task_id: str) -> Optional[Task]:
        ...

    def update(self, task_id: str, task: Task) -> Optional[Task]:
        ...

    def delete(self, task_id: str) -> bool:
        ...


class InMemoryDatabase:
    """In-memory task storage - suitable for development and testing.
    
    Can be replaced with a persistent implementation (e.g., PostgreSQL, MongoDB)
    by implementing the DatabaseInterface protocol.
    """

    def __init__(self):
        self._tasks: dict[str, Task] = {}

    def create(self, task: Task) -> Task:
        """Create a new task."""
        self._tasks[task.id] = task
        return task

    def get_all(self) -> list[Task]:
        """Get all tasks."""
        return list(self._tasks.values())

    def get_by_id(self, task_id: str) -> Optional[Task]:
        """Get a task by ID."""
        return self._tasks.get(task_id)

    def update(self, task_id: str, task: Task) -> Optional[Task]:
        """Update an existing task."""
        if task_id not in self._tasks:
            return None
        self._tasks[task_id] = task
        return task

    def delete(self, task_id: str) -> bool:
        """Delete a task. Returns True if deleted, False if not found."""
        return self._tasks.pop(task_id, None) is not None


# Global database instance
# In production, this could be replaced with a persistent database
# by changing this line to use a different implementation
db: DatabaseInterface = InMemoryDatabase()
