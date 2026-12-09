from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Response, status

from app.core.exceptions import ConflictError
from app.dependencies import (
    TaskFilters,
    get_store,
    get_task_or_404,
    pagination_params,
    require_admin,
    require_token,
)
from app.schemas.task import (
    SearchResults,
    TaskCreate,
    TaskOut,
    TaskReplace,
    TaskUpdate,
)
from app.store import TaskStore

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskOut])
def list_tasks(
    filters: TaskFilters = Depends(),
    page: dict = Depends(pagination_params),
    store: TaskStore = Depends(get_store),
):
    results = store.rows
    if filters.completed is not None:
        results = [t for t in results if t["completed"] == filters.completed]
    if filters.priority is not None:
        results = [t for t in results if t["priority"] == filters.priority.value]
    if filters.q is not None:
        needle = filters.q.lower()
        results = [t for t in results if needle in t["title"].lower()]
    return results[page["skip"] : page["skip"] + page["limit"]]

@router.get("/search", response_model=SearchResults)
def search_tasks(q: str, store: TaskStore = Depends(get_store)):
    matches = [t for t in store.rows if q.lower() in t["title"].lower()]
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
def create_task(payload: TaskCreate, store: TaskStore = Depends(get_store)):
    for existing in store.rows:
        if existing["title"].lower() == payload.title.lower():
            raise ConflictError(f"A task titled '{payload.title}' already exists")
    task = payload.model_dump()
    task["completed"] = False
    task["created_at"] = datetime.now(timezone.utc)
    task["internal_note"] = ""
    return store.add(task)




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
def delete_task(
    task: dict = Depends(get_task_or_404), store: TaskStore = Depends(get_store)
):
    store.remove(task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)



