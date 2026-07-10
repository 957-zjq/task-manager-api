"""Tests for data models."""
import sys
import os
from pathlib import Path

# Add project root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import pytest
from pydantic import ValidationError

from models import Task, TaskCreate, TaskUpdate, TaskStatus


class TestTaskModel:
    """Test cases for Task model."""

    def test_task_creation_defaults(self):
        """Test task creation with default values."""
        task = Task(title="Test Task")
        assert task.title == "Test Task"
        assert task.description == ""
        assert task.status == TaskStatus.TODO
        assert task.id is not None
        assert task.created_at is not None
        assert task.updated_at is not None

    def test_task_creation_with_all_fields(self):
        """Test task creation with all fields specified."""
        task = Task(
            title="Complete Task",
            description="Full description",
            status=TaskStatus.IN_PROGRESS
        )
        assert task.title == "Complete Task"
        assert task.description == "Full description"
        assert task.status == TaskStatus.IN_PROGRESS

    def test_task_status_enum_values(self):
        """Test TaskStatus enum values."""
        assert TaskStatus.TODO == "todo"
        assert TaskStatus.IN_PROGRESS == "in_progress"
        assert TaskStatus.DONE == "done"

    def test_task_id_auto_generation(self):
        """Test that task ID is auto-generated."""
        task1 = Task(title="Task 1")
        task2 = Task(title="Task 2")
        assert task1.id != task2.id
        assert len(task1.id) == 36  # UUID length


class TestTaskCreateModel:
    """Test cases for TaskCreate model."""

    def test_valid_task_create(self):
        """Test valid task creation payload."""
        payload = TaskCreate(title="New Task")
        assert payload.title == "New Task"
        assert payload.status == TaskStatus.TODO

    def test_title_validation_empty_string(self):
        """Test title validation rejects empty string."""
        with pytest.raises(ValidationError) as exc_info:
            TaskCreate(title="")
        assert "at least 1 character" in str(exc_info.value)

    def test_title_validation_whitespace_only(self):
        """Test title validation rejects whitespace-only string."""
        with pytest.raises(ValidationError) as exc_info:
            TaskCreate(title="   ")
        assert "Title cannot be empty or whitespace only" in str(exc_info.value)

    def test_title_validation_too_long(self):
        """Test title validation rejects overly long titles."""
        with pytest.raises(ValidationError):
            TaskCreate(title="x" * 201)

    def test_description_validation_too_long(self):
        """Test description validation rejects overly long descriptions."""
        with pytest.raises(ValidationError):
            TaskCreate(title="Valid Title", description="x" * 2001)


class TestTaskUpdateModel:
    """Test cases for TaskUpdate model."""

    def test_valid_task_update(self):
        """Test valid task update payload."""
        payload = TaskUpdate(title="Updated Task")
        assert payload.title == "Updated Task"
        assert payload.description is None
        assert payload.status is None

    def test_partial_update(self):
        """Test partial update with only status."""
        payload = TaskUpdate(status=TaskStatus.DONE)
        assert payload.status == TaskStatus.DONE
        assert payload.title is None

    def test_update_title_validation(self):
        """Test title validation on update."""
        with pytest.raises(ValidationError) as exc_info:
            TaskUpdate(title="   ")
        assert "Title cannot be empty or whitespace only" in str(exc_info.value)

    def test_empty_update_allowed(self):
        """Test that empty update is allowed (no changes)."""
        payload = TaskUpdate()
        assert payload.title is None
        assert payload.description is None
        assert payload.status is None
