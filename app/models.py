"""Task data models."""
from enum import Enum
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
import uuid


class TaskStatus(str, Enum):
    """Task status enumeration."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class Task(BaseModel):
    """Task model representing a task entity."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique task identifier")
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(default="", max_length=2000, description="Task description")
    status: TaskStatus = Field(default=TaskStatus.TODO, description="Task status: todo, in_progress, or done")
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z", description="Creation timestamp")
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z", description="Last update timestamp")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Complete API documentation",
                "description": "Write comprehensive API docs with examples",
                "status": "in_progress",
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T12:00:00Z"
            }
        }
    }


class TaskCreate(BaseModel):
    """Model for creating a new task."""
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(default="", max_length=2000, description="Task description")
    status: Optional[TaskStatus] = Field(default=TaskStatus.TODO, description="Initial task status")

    @field_validator('title')
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        """Validate title is not empty or whitespace only."""
        if not v.strip():
            raise ValueError('Title cannot be empty or whitespace only')
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "New task",
                "description": "Task description",
                "status": "todo"
            }
        }
    }


class TaskUpdate(BaseModel):
    """Model for updating an existing task."""
    title: Optional[str] = Field(default=None, min_length=1, max_length=200, description="Updated task title")
    description: Optional[str] = Field(default=None, max_length=2000, description="Updated task description")
    status: Optional[TaskStatus] = Field(default=None, description="Updated task status")

    @field_validator('title')
    @classmethod
    def title_not_empty(cls, v: Optional[str]) -> Optional[str]:
        """Validate title is not empty or whitespace only if provided."""
        if v is not None:
            if not v.strip():
                raise ValueError('Title cannot be empty or whitespace only')
            return v.strip()
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "Updated task",
                "description": "Updated description",
                "status": "done"
            }
        }
    }
