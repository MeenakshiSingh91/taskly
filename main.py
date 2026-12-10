from fastapi import FastAPI

from app.core.config import settings
from app.core.exceptions import TasklyError, taskly_error_handler
from app.routers import projects, tasks



app = FastAPI(
    title=settings.app_name,
    description="A task management API, built one day at a time.",
    version=settings.app_version,
)
app.add_exception_handler(TasklyError, taskly_error_handler)

app.include_router(tasks.router)
app.include_router(projects.router)



@app.get("/", tags=["meta"])
def read_root():
    return {"app": settings.app_name, "status": "ok", "version": settings.app_version}


@app.get("/health", tags=["meta"])
def health_check():
    return {"status": "healthy", "checks": {"api": "ok"}, "debug": settings.debug}
