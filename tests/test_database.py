"""Tests for database layer."""
import sys
import os
from pathlib import Path

# Add project root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import pytest

from database import InMemoryDatabase
from models import Task, TaskStatus


class TestInMemoryDatabase:
    """Test cases for in-memory database implementation."""

    @pytest.fixture
    def fresh_db(self):
        """Create a fresh database instance for each test."""
        return InMemoryDatabase()

    def test_create_task(self, fresh_db):
        """Test creating a task."""
        task = Task(title="Test Task")
        result = fresh_db.create(task)
        assert result.id == task.id
        assert result.title == "Test Task"

    def test_get_all_empty(self, fresh_db):
        """Test getting all tasks when empty."""
        tasks = fresh_db.get_all()
        assert tasks == []

    def test_get_all_with_tasks(self, fresh_db):
        """Test getting all tasks with data."""
        task1 = Task(title="Task 1")
        task2 = Task(title="Task 2")
        fresh_db.create(task1)
        fresh_db.create(task2)
        
        tasks = fresh_db.get_all()
        assert len(tasks) == 2
        assert task1 in tasks
        assert task2 in tasks

    def test_get_by_id_existing(self, fresh_db):
        """Test getting task by existing ID."""
        task = Task(title="Test Task")
        fresh_db.create(task)
        
        result = fresh_db.get_by_id(task.id)
        assert result is not None
        assert result.id == task.id

    def test_get_by_id_nonexistent(self, fresh_db):
        """Test getting task by non-existent ID."""
        result = fresh_db.get_by_id("nonexistent")
        assert result is None

    def test_update_existing_task(self, fresh_db):
        """Test updating an existing task."""
        task = Task(title="Original Title")
        fresh_db.create(task)
        
        updated_task = Task(
            id=task.id,
            title="Updated Title",
            description="Updated",
            status=TaskStatus.DONE
        )
        result = fresh_db.update(task.id, updated_task)
        
        assert result is not None
        assert result.title == "Updated Title"
        
        # Verify the update persisted
        stored = fresh_db.get_by_id(task.id)
        assert stored.title == "Updated Title"

    def test_update_nonexistent_task(self, fresh_db):
        """Test updating non-existent task returns None."""
        task = Task(title="Task")
        result = fresh_db.update("nonexistent", task)
        assert result is None

    def test_delete_existing_task(self, fresh_db):
        """Test deleting an existing task."""
        task = Task(title="To Delete")
        fresh_db.create(task)
        
        result = fresh_db.delete(task.id)
        assert result is True
        
        # Verify task is gone
        assert fresh_db.get_by_id(task.id) is None

    def test_delete_nonexistent_task(self, fresh_db):
        """Test deleting non-existent task returns False."""
        result = fresh_db.delete("nonexistent")
        assert result is False

    def test_task_isolation(self, fresh_db):
        """Test that task IDs are isolated between instances."""
        db2 = InMemoryDatabase()
        
        task1 = Task(title="Task in DB1")
        task2 = Task(title="Task in DB2")
        
        fresh_db.create(task1)
        db2.create(task2)
        
        # Each DB should only see its own tasks
        assert len(fresh_db.get_all()) == 1
        assert len(db2.get_all()) == 1
        assert fresh_db.get_by_id(task2.id) is None
        assert db2.get_by_id(task1.id) is None

    def test_multiple_operations(self, fresh_db):
        """Test multiple CRUD operations in sequence."""
        # Create
        task = Task(title="Task")
        fresh_db.create(task)
        
        # Read
        assert fresh_db.get_by_id(task.id) is not None
        
        # Update
        updated = Task(id=task.id, title="Updated", status=TaskStatus.DONE)
        fresh_db.update(task.id, updated)
        
        # Read again
        retrieved = fresh_db.get_by_id(task.id)
        assert retrieved.title == "Updated"
        assert retrieved.status == TaskStatus.DONE
        
        # Delete
        fresh_db.delete(task.id)
        
        # Verify deletion
        assert fresh_db.get_by_id(task.id) is None
        assert len(fresh_db.get_all()) == 0
