from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Response, status

from app.core.exceptions import ConflictError, NotFoundError

from app.dependencies import TaskFilters, pagination_params, require_admin, require_token

from app.schemas.task import (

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
def get_task_or_404(task_id: int) -> dict:
    task = find_task(task_id)
    if task is None:
        raise NotFoundError(f"Task {task_id} not found")
    return task


@router.get("", response_model=list[TaskOut])
def list_tasks(
    filters: TaskFilters = Depends(),
    page: dict = Depends(pagination_params),
):
    results = tasks
    if filters.completed is not None:
        results = [t for t in results if t["completed"] == filters.completed]
    if filters.priority is not None:
        results = [t for t in results if t["priority"] == filters.priority.value]
    if filters.q is not None:
        needle = filters.q.lower()
        results = [t for t in results if needle in t["title"].lower()]
    return results[page["skip"] : page["skip"] + page["limit"]]


@router.get("/search", response_model=SearchResults)
def search_tasks(q: str):
    matches = [t for t in tasks if q.lower() in t["title"].lower()]
    return {"query": q, "count": len(matches), "results": matches}


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task: dict = Depends(get_task_or_404)):
    return task




@router.post(
    "",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_token)],
)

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



@router.put(
    "/{task_id}", response_model=TaskOut, dependencies=[Depends(require_token)]
)

def replace_task(payload: TaskReplace, task: dict = Depends(get_task_or_404)):
    for existing in tasks:
        if existing["id"] != task["id"] and existing["title"].lower() == payload.title.lower():
            raise ConflictError(f"A task titled '{payload.title}' already exists")
    task.update(payload.model_dump())
    return task


@router.patch(
    "/{task_id}", response_model=TaskOut, dependencies=[Depends(require_token)]
)

def update_task(payload: TaskUpdate, task: dict = Depends(get_task_or_404)):
    updates = payload.model_dump(exclude_unset=True)
    task.update(updates)
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)

def delete_task(task: dict = Depends(get_task_or_404)):
    tasks.remove(task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


