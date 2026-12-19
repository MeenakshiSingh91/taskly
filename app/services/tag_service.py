from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.models.tag import Tag
from app.models.task import Task
from app.repositories import tag_repository
from app.schemas.tag import TagCreate


def _commit_or_conflict(session: Session, name: str) -> None:
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise ConflictError(f"A tag named '{name}' already exists") from error


def list_tags(session: Session, *, skip: int = 0, limit: int = 10) -> list[Tag]:
    return tag_repository.list_all(session, skip=skip, limit=limit)


def create_tag(session: Session, payload: TagCreate) -> Tag:
    tag = Tag(**payload.model_dump())
    tag_repository.add(session, tag)
    _commit_or_conflict(session, tag.name)
    session.refresh(tag)
    return tag


def delete_tag(session: Session, tag: Tag) -> None:
    tag_repository.remove(session, tag)
    session.commit()


def attach_tag(session: Session, task: Task, tag: Tag) -> Task:
    if tag not in task.tags:
        task.tags.append(tag)
        session.commit()
    session.refresh(task)
    return task


def detach_tag(session: Session, task: Task, tag: Tag) -> Task:
    if tag in task.tags:
        task.tags.remove(tag)
        session.commit()
    session.refresh(task)
    return task
