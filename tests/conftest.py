"""Pytest configuration and fixtures."""
import sys
import os
from pathlib import Path

# Add project root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import pytest
from fastapi.testclient import TestClient

from app import app  # noqa: F401
from database import db


@pytest.fixture
def client():
    """Create a test client with fresh database."""
    # Reset database before each test
    db._tasks.clear()
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_task(client):
    """Create a sample task for testing."""
    response = client.post("/api/tasks/", json={
        "title": "Test Task",
        "description": "Test Description",
        "status": "todo"
    })
    return response.json()
