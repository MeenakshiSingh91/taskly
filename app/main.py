from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.exceptions import (
    TasklyError,
    http_error_handler,
    taskly_error_handler,
    unhandled_error_handler,
    validation_error_handler,
)
from app.routers import projects, tags, tasks

app = FastAPI(
    title=settings.app_name,
    description="A task management API, built one day at a time.",
    version=settings.app_version,
)

app.add_exception_handler(TasklyError, taskly_error_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)
app.add_exception_handler(StarletteHTTPException, http_error_handler)
app.add_exception_handler(Exception, unhandled_error_handler)

app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(tags.router)


@app.get("/", tags=["meta"])
def read_root():
    return {"app": settings.app_name, "status": "ok", "version": settings.app_version}


@app.get("/health", tags=["meta"])
def health_check():
    return {"status": "healthy", "checks": {"api": "ok"}, "debug": settings.debug}
