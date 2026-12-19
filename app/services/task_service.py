from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, UnprocessableError
from app.models.task import Task
from app.repositories import task_repository
from app.schemas.task import Priority, TaskCreate, TaskReplace, TaskUpdate



DUPLICATE_ENTRY = 1062
FOREIGN_KEY_FAILED = 1452


def _commit_or_translate(session: Session, task: Task) -> None:
    title, project_id = task.title, task.project_id
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        code = error.orig.args[0]
        if code == DUPLICATE_ENTRY:
            raise ConflictError(f"A task titled '{title}' already exists") from error
        if code == FOREIGN_KEY_FAILED:
            raise UnprocessableError(f"Project {project_id} does not exist") from error
        raise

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


def create_task(session: Session, payload: TaskCreate) -> Task:
    task = Task(**payload.model_dump())
    task_repository.add(session, task)
    _commit_or_translate(session, task)
    session.refresh(task)
    return task



def replace_task(session: Session, task: Task, payload: TaskReplace) -> Task:
    for field, value in payload.model_dump().items():
        setattr(task, field, value)
    _commit_or_translate(session, task)
    session.refresh(task)
    return task


def update_task(session: Session, task: Task, payload: TaskUpdate) -> Task:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    _commit_or_translate(session, task)
    session.refresh(task)
    return task


def delete_task(session: Session, task: Task) -> None:
    task_repository.remove(session, task)
    session.commit()
