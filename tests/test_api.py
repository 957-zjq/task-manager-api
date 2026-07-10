"""Tests for API endpoints."""
import sys
import os
from pathlib import Path

# Add project root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import pytest

from database import db
from models import TaskStatus


class TestHealthEndpoint:
    """Test cases for health check endpoint."""

    def test_health_check(self, client):
        """Test health check returns OK."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "version" in data

    def test_health_check_with_tasks(self, client):
        """Test health check returns correct task count."""
        # Create some tasks
        client.post("/api/tasks/", json={"title": "Task 1"})
        client.post("/api/tasks/", json={"title": "Task 2"})
        
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["tasks_count"] == 2


class TestRootEndpoint:
    """Test cases for root endpoint."""

    def test_root_endpoint(self, client):
        """Test root endpoint returns API info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "docs" in data
        assert "/docs" in data["docs"]


class TestListTasks:
    """Test cases for listing tasks."""

    def test_list_empty_tasks(self, client):
        """Test listing tasks when none exist."""
        response = client.get("/api/tasks/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_tasks(self, client, sample_task):
        """Test listing tasks returns created tasks."""
        response = client.get("/api/tasks/")
        assert response.status_code == 200
        tasks = response.json()
        assert len(tasks) == 1
        assert tasks[0]["title"] == "Test Task"

    def test_list_multiple_tasks(self, client):
        """Test listing multiple tasks."""
        # Create multiple tasks
        for i in range(3):
            client.post("/api/tasks/", json={"title": f"Task {i}"})
        
        response = client.get("/api/tasks/")
        assert response.status_code == 200
        tasks = response.json()
        assert len(tasks) == 3


class TestGetTask:
    """Test cases for getting a single task."""

    def test_get_existing_task(self, client, sample_task):
        """Test getting an existing task."""
        task_id = sample_task["id"]
        response = client.get(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == "Test Task"

    def test_get_nonexistent_task(self, client):
        """Test getting a non-existent task returns 404."""
        response = client.get("/api/tasks/nonexistent-id")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_get_task_invalid_id(self, client):
        """Test getting task with special characters in ID."""
        response = client.get("/api/tasks/invalid<id>")
        assert response.status_code == 404


class TestCreateTask:
    """Test cases for creating tasks."""

    def test_create_task_minimal(self, client):
        """Test creating task with minimal data."""
        response = client.post("/api/tasks/", json={"title": "New Task"})
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "New Task"
        assert data["status"] == "todo"
        assert "id" in data
        assert "created_at" in data

    def test_create_task_full(self, client):
        """Test creating task with all fields."""
        payload = {
            "title": "Full Task",
            "description": "Complete description",
            "status": "in_progress"
        }
        response = client.post("/api/tasks/", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Full Task"
        assert data["description"] == "Complete description"
        assert data["status"] == "in_progress"

    def test_create_task_invalid_title_empty(self, client):
        """Test creating task with empty title returns 422."""
        response = client.post("/api/tasks/", json={"title": ""})
        assert response.status_code == 422

    def test_create_task_invalid_title_whitespace(self, client):
        """Test creating task with whitespace-only title returns 422."""
        response = client.post("/api/tasks/", json={"title": "   "})
        assert response.status_code == 422

    def test_create_task_missing_title(self, client):
        """Test creating task without title returns 422."""
        response = client.post("/api/tasks/", json={"description": "No title"})
        assert response.status_code == 422

    def test_create_task_invalid_status(self, client):
        """Test creating task with invalid status returns 422."""
        response = client.post("/api/tasks/", json={
            "title": "Task",
            "status": "invalid_status"
        })
        assert response.status_code == 422


class TestUpdateTask:
    """Test cases for updating tasks."""

    def test_update_task_title(self, client, sample_task):
        """Test updating task title."""
        task_id = sample_task["id"]
        response = client.put(f"/api/tasks/{task_id}", json={"title": "Updated Title"})
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["description"] == "Test Description"  # Unchanged

    def test_update_task_status(self, client, sample_task):
        """Test updating task status."""
        task_id = sample_task["id"]
        response = client.put(f"/api/tasks/{task_id}", json={"status": "done"})
        assert response.status_code == 200
        assert response.json()["status"] == "done"

    def test_update_task_full(self, client, sample_task):
        """Test updating all task fields."""
        task_id = sample_task["id"]
        payload = {
            "title": "Completely Updated",
            "description": "New description",
            "status": "in_progress"
        }
        response = client.put(f"/api/tasks/{task_id}", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Completely Updated"
        assert data["description"] == "New description"
        assert data["status"] == "in_progress"

    def test_update_nonexistent_task(self, client):
        """Test updating non-existent task returns 404."""
        response = client.put("/api/tasks/nonexistent", json={"title": "Update"})
        assert response.status_code == 404

    def test_update_task_invalid_title(self, client, sample_task):
        """Test updating task with invalid title returns 422."""
        task_id = sample_task["id"]
        response = client.put(f"/api/tasks/{task_id}", json={"title": ""})
        assert response.status_code == 422

    def test_update_task_timestamp_changes(self, client, sample_task):
        """Test that updated_at timestamp changes on update."""
        task_id = sample_task["id"]
        original_updated_at = sample_task["updated_at"]
        
        response = client.put(f"/api/tasks/{task_id}", json={"title": "Updated"})
        assert response.status_code == 200
        new_updated_at = response.json()["updated_at"]
        assert new_updated_at != original_updated_at


class TestDeleteTask:
    """Test cases for deleting tasks."""

    def test_delete_existing_task(self, client, sample_task):
        """Test deleting an existing task."""
        task_id = sample_task["id"]
        response = client.delete(f"/api/tasks/{task_id}")
        assert response.status_code == 204
        
        # Verify task is deleted
        get_response = client.get(f"/api/tasks/{task_id}")
        assert get_response.status_code == 404

    def test_delete_nonexistent_task(self, client):
        """Test deleting non-existent task returns 404."""
        response = client.delete("/api/tasks/nonexistent")
        assert response.status_code == 404

    def test_delete_task_removed_from_list(self, client, sample_task):
        """Test that deleted task no longer appears in list."""
        task_id = sample_task["id"]
        
        # Verify task exists
        list_response = client.get("/api/tasks/")
        assert len(list_response.json()) == 1
        
        # Delete task
        client.delete(f"/api/tasks/{task_id}")
        
        # Verify task is gone
        list_response = client.get("/api/tasks/")
        assert len(list_response.json()) == 0


class TestPatchTaskStatus:
    """Test cases for patching task status."""

    def test_patch_status_to_done(self, client, sample_task):
        """Test patching task status to done."""
        task_id = sample_task["id"]
        response = client.patch(f"/api/tasks/{task_id}/status?new_status=done")
        assert response.status_code == 200
        assert response.json()["status"] == "done"

    def test_patch_status_to_in_progress(self, client, sample_task):
        """Test patching task status to in_progress."""
        task_id = sample_task["id"]
        response = client.patch(f"/api/tasks/{task_id}/status?new_status=in_progress")
        assert response.status_code == 200
        assert response.json()["status"] == "in_progress"

    def test_patch_status_nonexistent_task(self, client):
        """Test patching status of non-existent task returns 404."""
        response = client.patch("/api/tasks/nonexistent/status?new_status=done")
        assert response.status_code == 404

    def test_patch_status_invalid_status(self, client, sample_task):
        """Test patching with invalid status returns 422."""
        task_id = sample_task["id"]
        response = client.patch(f"/api/tasks/{task_id}/status?new_status=invalid")
        assert response.status_code == 422

    def test_patch_status_timestamp_updates(self, client, sample_task):
        """Test that updated_at changes when status is patched."""
        task_id = sample_task["id"]
        original_updated_at = sample_task["updated_at"]

        response = client.patch(f"/api/tasks/{task_id}/status?new_status=done")
        assert response.status_code == 200
        assert response.json()["updated_at"] != original_updated_at
