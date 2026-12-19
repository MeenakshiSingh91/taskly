from fastapi import Depends, Header, Query

from app.core.config import settings
from app.core.exceptions import NotFoundError, UnauthorizedError
from app.schemas.task import Priority
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app.models.task import Task
from app.models.project import Project
from app.models.task import Task
from app.repositories import project_repository, task_repository


from app.repositories import task_repository
from app.models.project import Project
from app.models.tag import Tag
from app.models.task import Task
from app.repositories import project_repository, tag_repository, task_repository



def get_db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()





def get_project_or_404(project_id: int, db: Session = Depends(get_db)) -> Project:
    project = project_repository.get(db, project_id)
    if project is None:
        raise NotFoundError(f"Project {project_id} not found")
    return project


def get_tag_or_404(tag_id: int, db: Session = Depends(get_db)) -> Tag:
    tag = tag_repository.get(db, tag_id)
    if tag is None:
        raise NotFoundError(f"Tag {tag_id} not found")
    return tag

def get_task_or_404(task_id: int, db: Session = Depends(get_db)) -> Task:
    task = task_repository.get(db, task_id)
    if task is None:
        raise NotFoundError(f"Task {task_id} not found")
    return task



def pagination_params(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(
        default=settings.default_page_size, ge=1, le=settings.max_page_size
    ),
) -> dict:
    return {"skip": skip, "limit": limit}


class TaskFilters:
    def __init__(
        self,
        completed: bool | None = None,
        priority: Priority | None = None,
        q: str | None = Query(default=None, min_length=1, max_length=100),
    ):
        self.completed = completed
        self.priority = priority
        self.q = q


def require_token(x_token: str | None = Header(default=None)) -> str:
    if x_token is None:
        raise UnauthorizedError("Missing X-Token header")
    if x_token not in (settings.api_token, settings.admin_token):
        raise UnauthorizedError("Invalid API token")
    return x_token


def require_admin(token: str = Depends(require_token)) -> str:
    if token != settings.admin_token:
        raise UnauthorizedError("This action needs an admin token")
    return token
