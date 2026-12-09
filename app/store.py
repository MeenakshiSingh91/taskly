from datetime import datetime, timezone

from app.core.config import settings

rows: list[dict] = [
    {
        "id": 1,
        "title": "Buy milk",
        "description": "Semi-skimmed",
        "completed": False,
        "priority": "medium",
        "created_at": datetime(2026, 8, 30, 9, 0, tzinfo=timezone.utc),
        "internal_note": "seeded for the demo",
    },
    {
        "id": 2,
        "title": "Write report",
        "description": "Q3 numbers",
        "completed": True,
        "priority": "high",
        "created_at": datetime(2026, 8, 30, 10, 30, tzinfo=timezone.utc),
        "internal_note": "do not show this to the client",
    },
    {
        "id": 3,
        "title": "Call dentist",
        "description": None,
        "completed": False,
        "priority": "low",
        "created_at": datetime(2026, 8, 31, 8, 15, tzinfo=timezone.utc),
        "internal_note": "",
    },
]
_next_id = 4


class TaskStore:
    """Ek request ke liye store ka darwaza. Day 9 mein iski jagah database session aayega."""

    def __init__(self) -> None:
        self.rows = rows
        self.is_open = True
        if settings.debug:
            print("store: opened")

    def get(self, task_id: int) -> dict | None:
        for task in self.rows:
            if task["id"] == task_id:
                return task
        return None

    def add(self, task: dict) -> dict:
        global _next_id
        task["id"] = _next_id
        _next_id += 1
        self.rows.append(task)
        return task

    def remove(self, task: dict) -> None:
        self.rows.remove(task)

    def close(self) -> None:
        self.is_open = False
        if settings.debug:
            print("store: closed")
