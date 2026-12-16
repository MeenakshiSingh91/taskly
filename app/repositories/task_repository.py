from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import Priority


def get(session: Session, task_id: int) -> Task | None:
    return session.get(Task, task_id)


def list_all(
    session: Session,
    *,
    completed: bool | None = None,
    priority: Priority | None = None,
    q: str | None = None,
    project_id: int | None = None,
    skip: int = 0,
    limit: int = 10,
) -> list[Task]:
    statement = select(Task)
    if project_id is not None:
        statement = statement.where(Task.project_id == project_id)
    if completed is not None:
        statement = statement.where(Task.completed == completed)
    if priority is not None:
        statement = statement.where(Task.priority == priority)
    if q is not None:
        statement = statement.where(Task.title.like(f"%{q}%"))
    statement = statement.order_by(Task.id).offset(skip).limit(limit)
    return list(session.scalars(statement))


def search(session: Session, q: str) -> list[Task]:
    statement = select(Task).where(Task.title.like(f"%{q}%")).order_by(Task.id)
    return list(session.scalars(statement))


def add(session: Session, task: Task) -> None:
    session.add(task)


def remove(session: Session, task: Task) -> None:
    session.delete(task)