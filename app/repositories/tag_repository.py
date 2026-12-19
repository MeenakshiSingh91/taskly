from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tag import Tag


def get(session: Session, tag_id: int) -> Tag | None:
    return session.get(Tag, tag_id)


def list_all(session: Session, *, skip: int = 0, limit: int = 10) -> list[Tag]:
    statement = select(Tag).order_by(Tag.name).offset(skip).limit(limit)
    return list(session.scalars(statement))


def add(session: Session, tag: Tag) -> None:
    session.add(tag)


def remove(session: Session, tag: Tag) -> None:
    session.delete(tag)
