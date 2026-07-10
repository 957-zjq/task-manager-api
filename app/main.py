"""Task Manager API - Main application entry point."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from contextlib import asynccontextmanager

from app.routers import tasks
from app.middleware import LoggingMiddleware, ErrorLoggingMiddleware
from app.models import TaskStatus


# Configure rate limiter
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("Task Manager API starting up...")
    yield
    # Shutdown
    print("Task Manager API shutting down...")


# Create FastAPI application
app = FastAPI(
    title="Task Manager API",
    description="""
    A RESTful Task Manager API service with full CRUD operations.
    
    ## Features
    * **Create, Read, Update, Delete** tasks
    * **Status tracking**: todo, in_progress, done
    * **Rate limiting** protection
    * **Comprehensive logging**
    * **Input validation** and error handling
    
    ## Task Status
    * `todo` - Task is pending
    * `in_progress` - Task is being worked on
    * `done` - Task is completed
    """,
    version="1.0.0",
    contact={
        "name": "Task Manager API Support",
        "email": "support@example.com"
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    },
    lifespan=lifespan
)

# Add rate limiter to app state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add middleware (order matters - first added is outermost)
app.add_middleware(ErrorLoggingMiddleware)
app.add_middleware(LoggingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tasks.router)


@app.get("/health", tags=["health"])
@limiter.limit("60/minute")
async def health_check(request: Request):
    """
    Health check endpoint.
    
    Returns the current service status and basic statistics.
    """
    from app.database import db
    tasks_count = len(db.get_all())
    return {
        "status": "ok",
        "version": "1.0.0",
        "tasks_count": tasks_count
    }


@app.get("/", tags=["root"])
@limiter.limit("30/minute")
async def root(request: Request):
    """API root endpoint with basic information."""
    return {
        "message": "Welcome to Task Manager API",
        "docs": "/docs",
        "health": "/health",
        "api": "/tasks"
    }


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions gracefully."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred. Please try again later."
        }
    )
