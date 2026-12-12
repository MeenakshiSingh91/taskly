from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column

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
    project_id: Mapped[int | None] = mapped_column(INTEGER(unsigned=True))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
