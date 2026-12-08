from datetime import datetime, timezone
from enum import Enum

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field, field_validator

app = FastAPI(
    title="Taskly",
    description="A task management API, built one day at a time.",
    version="0.3.0",
)


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    priority: Priority = Priority.MEDIUM

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("title must not be blank or only spaces")
        return cleaned


class TaskReplace(TaskCreate):
    completed: bool = False


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    priority: Priority | None = None
    completed: bool | None = None


class TaskOut(BaseModel):
    id: int
    title: str
    description: str | None
    completed: bool
    priority: Priority
    created_at: datetime


class SearchResults(BaseModel):
    query: str
    count: int
    results: list[TaskOut]


tasks = [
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
next_id = 4


def find_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


@app.get("/")
def read_root():
    return {"app": "Taskly", "status": "ok", "version": "0.3.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy", "checks": {"api": "ok"}}


@app.get("/tasks", response_model=list[TaskOut])
def list_tasks(
    completed: bool | None = None,
    priority: Priority | None = None,
    skip: int = 0,
    limit: int = Query(default=10, ge=1, le=100),
):
    results = tasks
    if completed is not None:
        results = [t for t in results if t["completed"] == completed]
    if priority is not None:
        results = [t for t in results if t["priority"] == priority.value]
    return results[skip : skip + limit]


@app.get("/tasks/search", response_model=SearchResults)
def search_tasks(q: str):
    matches = [t for t in tasks if q.lower() in t["title"].lower()]
    return {"query": q, "count": len(matches), "results": matches}


@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task


@app.post("/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate):
    global next_id
    task = payload.model_dump()
    task["id"] = next_id
    task["completed"] = False
    task["created_at"] = datetime.now(timezone.utc)
    task["internal_note"] = ""
    tasks.append(task)
    next_id += 1
    return task


@app.put("/tasks/{task_id}", response_model=TaskOut)
def replace_task(task_id: int, payload: TaskReplace):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    task.update(payload.model_dump())
    return task


@app.patch("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    updates = payload.model_dump(exclude_unset=True)
    task.update(updates)
    return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    tasks.remove(task)
    return None
