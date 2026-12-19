from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.models.project import Project
from app.repositories import project_repository
from app.schemas.project import ProjectCreate, ProjectUpdate


def _commit_or_conflict(session: Session, name: str) -> None:
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise ConflictError(f"A project named '{name}' already exists") from error


def list_projects(session: Session, *, skip: int = 0, limit: int = 10) -> list[Project]:
    return project_repository.list_all(session, skip=skip, limit=limit)


def create_project(session: Session, payload: ProjectCreate) -> Project:
    project = Project(**payload.model_dump())
    project_repository.add(session, project)
    _commit_or_conflict(session, project.name)
    session.refresh(project)
    return project


def update_project(
    session: Session, project: Project, payload: ProjectUpdate
) -> Project:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    _commit_or_conflict(session, project.name)
    session.refresh(project)
    return project


def delete_project(session: Session, project: Project) -> None:
    project_repository.remove(session, project)
    session.commit()
