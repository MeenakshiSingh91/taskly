from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, UnprocessableError
from app.models.task import Task
from app.repositories import task_repository
from app.schemas.task import Priority, TaskCreate, TaskReplace, TaskUpdate
from app.store import ProjectStore


def _commit_or_conflict(session: Session, title: str) -> None:
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise ConflictError(f"A task titled '{title}' already exists") from error


def _ensure_project_exists(store: ProjectStore, project_id: int | None) -> None:
    if project_id is None:
        return
    if store.get(project_id) is None:
        raise UnprocessableError(f"Project {project_id} does not exist")


def list_tasks(
    session: Session,
    *,
    completed: bool | None = None,
    priority: Priority | None = None,
    q: str | None = None,
    project_id: int | None = None,
    skip: int = 0,
    limit: int = 10,
) -> list[Task]:
    return task_repository.list_all(
        session,
        completed=completed,
        priority=priority,
        q=q,
        project_id=project_id,
        skip=skip,
        limit=limit,
    )


def search_tasks(session: Session, q: str) -> dict:
    matches = task_repository.search(session, q)
    return {"query": q, "count": len(matches), "results": matches}


def create_task(
    session: Session, project_store: ProjectStore, payload: TaskCreate
) -> Task:
    _ensure_project_exists(project_store, payload.project_id)
    task = Task(**payload.model_dump())
    task_repository.add(session, task)
    _commit_or_conflict(session, task.title)
    session.refresh(task)
    return task


def replace_task(session: Session, task: Task, payload: TaskReplace) -> Task:
    for field, value in payload.model_dump().items():
        setattr(task, field, value)
    _commit_or_conflict(session, task.title)
    session.refresh(task)
    return task


def update_task(
    session: Session, project_store: ProjectStore, task: Task, payload: TaskUpdate
) -> Task:
    updates = payload.model_dump(exclude_unset=True)
    if "project_id" in updates:
        _ensure_project_exists(project_store, updates["project_id"])
    for field, value in updates.items():
        setattr(task, field, value)
    _commit_or_conflict(session, task.title)
    session.refresh(task)
    return task


def delete_task(session: Session, task: Task) -> None:
    task_repository.remove(session, task)
    session.commit()
