from fastapi import FastAPI

from app.core.config import settings
from app.core.exceptions import TasklyError, taskly_error_handler
from app.routers import projects, tasks
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.db import engine





app = FastAPI(
    title=settings.app_name,
    description="A task management API, built one day at a time.",
    version=settings.app_version,
)
app.add_exception_handler(TasklyError, taskly_error_handler)

app.include_router(tasks.router)
app.include_router(projects.router)

app.include_router(tags.router)


@app.get("/", tags=["meta"])
def read_root():
    return {"app": settings.app_name, "status": "ok", "version": settings.app_version}


@app.get("/health", tags=["meta"])
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        database = "ok"
    except SQLAlchemyError:
        database = "down"

    healthy = database == "ok"
    return JSONResponse(
        status_code=200 if healthy else 503,
        content={
            "status": "healthy" if healthy else "unhealthy",
            "checks": {"api": "ok", "database": database},
            "debug": settings.debug,
        },
    )
