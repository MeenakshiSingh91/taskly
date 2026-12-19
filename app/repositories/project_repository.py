from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project


def get(session: Session, project_id: int) -> Project | None:
    return session.get(Project, project_id)


def list_all(session: Session, *, skip: int = 0, limit: int = 10) -> list[Project]:
    statement = select(Project).order_by(Project.id).offset(skip).limit(limit)
    return list(session.scalars(statement))


def add(session: Session, project: Project) -> None:
    session.add(project)


def remove(session: Session, project: Project) -> None:
    session.delete(project)