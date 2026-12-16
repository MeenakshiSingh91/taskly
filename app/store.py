from datetime import datetime, timezone

from app.core.config import settings

project_rows: list[dict] = [
    {
        "id": 1,
        "name": "Home",
        "description": "Ghar ke kaam",
        "created_at": datetime(2026, 8, 29, 7, 0, tzinfo=timezone.utc),
    },
    {
        "id": 2,
        "name": "Work",
        "description": None,
        "created_at": datetime(2026, 8, 29, 7, 5, tzinfo=timezone.utc),
    },
]
_next_project_id = 3


class ProjectStore:
    """Projects abhi bhi memory mein hain. Day 11 mein ye bhi database mein jaayenge."""

    def __init__(self) -> None:
        self.rows = project_rows
        self.is_open = True
        if settings.debug:
            print("project store: opened")

    def get(self, project_id: int) -> dict | None:
        for project in self.rows:
            if project["id"] == project_id:
                return project
        return None

    def add(self, project: dict) -> dict:
        global _next_project_id
        project["id"] = _next_project_id
        _next_project_id += 1
        self.rows.append(project)
        return project

    def remove(self, project: dict) -> None:
        self.rows.remove(project)

    def close(self) -> None:
        self.is_open = False
        if settings.debug:
            print("project store: closed")
