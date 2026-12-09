from datetime import datetime, timezone

from fastapi import APIRouter, Query, Response, status

from app.core.exceptions import ConflictError, NotFoundError


from app.core.config import settings
from app.schemas.task import (
    Priority,
    SearchResults,
    TaskCreate,
    TaskOut,
    TaskReplace,
    TaskUpdate,
)

router = APIRouter(prefix="/tasks", tags=["tasks"])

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


@router.get("", response_model=list[TaskOut])
def list_tasks(
    completed: bool | None = None,
    priority: Priority | None = None,
    skip: int = 0,
    limit: int = Query(default=settings.default_page_size, ge=1, le=settings.max_page_size),
):
    results = tasks
    if completed is not None:
        results = [t for t in results if t["completed"] == completed]
    if priority is not None:
        results = [t for t in results if t["priority"] == priority.value]
    return results[skip : skip + limit]


@router.get("/search", response_model=SearchResults)
def search_tasks(q: str):
    matches = [t for t in tasks if q.lower() in t["title"].lower()]
    return {"query": q, "count": len(matches), "results": matches}


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        raise NotFoundError(f"Task {task_id} not found")
    return task



@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate):
    global next_id
    for existing in tasks:
        if existing["title"].lower() == payload.title.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A task titled '{payload.title}' already exists",
            )
    task = payload.model_dump()
    task["id"] = next_id
    task["completed"] = False
    task["created_at"] = datetime.now(timezone.utc)
    task["internal_note"] = ""
    tasks.append(task)
    next_id += 1
    return task



@router.put("/{task_id}", response_model=TaskOut)
def replace_task(task_id: int, payload: TaskReplace):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    task.update(payload.model_dump())
    return task


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    updates = payload.model_dump(exclude_unset=True)
    task.update(updates)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    tasks.remove(task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

