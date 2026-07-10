"""Task API routes - CRUD operations."""
from fastapi import APIRouter, HTTPException, status, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from datetime import datetime
from typing import List

from app.models import Task, TaskCreate, TaskUpdate, TaskStatus
from app.database import db

# Create router with rate limiter
limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/tasks", tags=["tasks"], redirect_slashes=False)


@router.get("/", response_model=List[Task], summary="List all tasks")
@limiter.limit("100/minute")
async def list_tasks(request: Request):
    """
    Get a list of all tasks.
    
    Returns all tasks in the system regardless of status.
    """
    return db.get_all()


@router.get("/{task_id}", response_model=Task, summary="Get task by ID")
@limiter.limit("100/minute")
async def get_task(request: Request, task_id: str):
    """
    Get a single task by its ID.
    
    - **task_id**: The unique identifier of the task
    
    Returns 404 if task not found.
    """
    task = db.get_by_id(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id '{task_id}' not found"
        )
    return task


@router.post("/", response_model=Task, status_code=status.HTTP_201_CREATED, summary="Create new task")
@limiter.limit("30/minute")
async def create_task(request: Request, payload: TaskCreate):
    """
    Create a new task.
    
    - **title**: Required, 1-200 characters
    - **description**: Optional, max 2000 characters
    - **status**: Optional, defaults to "todo"
    
    Returns the created task with generated ID and timestamps.
    """
    task = Task(
        title=payload.title,
        description=payload.description,
        status=payload.status or TaskStatus.TODO
    )
    db.create(task)
    return task


@router.put("/{task_id}", response_model=Task, summary="Update task")
@limiter.limit("30/minute")
async def update_task(request: Request, task_id: str, payload: TaskUpdate):
    """
    Update an existing task.
    
    - **task_id**: The unique identifier of the task to update
    - **title**: Optional, 1-200 characters
    - **description**: Optional, max 2000 characters
    - **status**: Optional, one of: todo, in_progress, done
    
    Only provided fields will be updated. Returns 404 if task not found.
    """
    existing = db.get_by_id(task_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id '{task_id}' not found"
        )

    # Build update data
    update_data = payload.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow().isoformat() + "Z"
    
    updated_task = existing.model_copy(update=update_data)
    db.update(task_id, updated_task)
    return updated_task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete task")
@limiter.limit("30/minute")
async def delete_task(request: Request, task_id: str):
    """
    Delete a task by ID.
    
    - **task_id**: The unique identifier of the task to delete
    
    Returns 204 on success, 404 if task not found.
    """
    if not db.delete(task_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id '{task_id}' not found"
        )


@router.patch("/{task_id}/status", response_model=Task, summary="Update task status")
@limiter.limit("30/minute")
async def update_task_status(request: Request, task_id: str, new_status: TaskStatus):
    """
    Quickly update only the status of a task.
    
    - **task_id**: The unique identifier of the task
    - **new_status**: New status value (todo, in_progress, done)
    
    Convenience endpoint for status transitions.
    """
    existing = db.get_by_id(task_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id '{task_id}' not found"
        )

    update_data = {
        "status": new_status,
        "updated_at": datetime.utcnow().isoformat() + "Z"
    }
    updated_task = existing.model_copy(update=update_data)
    db.update(task_id, updated_task)
    return updated_task
