from datetime import datetime
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from.project import Project
    from.tag import Tag
from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.schemas.task import Priority


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = (UniqueConstraint("title", name="uq_tasks_title"),)

    id: Mapped[int] = mapped_column(INTEGER(unsigned=True), primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    completed: Mapped[bool] = mapped_column(Boolean, server_default="0")
    priority: Mapped[Priority] = mapped_column(
        Enum(Priority, values_callable=lambda enum: [m.value for m in enum]),
        server_default="medium",
    )
    project_id: Mapped[int | None] = mapped_column(
        INTEGER(unsigned=True), ForeignKey("projects.id", ondelete="SET NULL")
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    project: Mapped["Project | None"] = relationship(back_populates="tasks")
    tags: Mapped[list["Tag"]] = relationship(
        secondary="task_tags", back_populates="tasks"
    )
