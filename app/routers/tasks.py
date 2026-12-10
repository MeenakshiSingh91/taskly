from fastapi import APIRouter, Depends, Response, status
from app.store import ProjectStore, TaskStore

from app.dependencies import (
    TaskFilters,
    get_project_store,
    get_store,
    get_task_or_404,
    pagination_params,
    require_admin,
    require_token,
    ProjectStore,
)


from app.schemas.task import (
    SearchResults,
    TaskCreate,
    TaskOut,
    TaskReplace,
    TaskUpdate,
)
from app.services import task_service
from app.store import TaskStore

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskOut])
def list_tasks(
    filters: TaskFilters = Depends(),
    page: dict = Depends(pagination_params),
    store: TaskStore = Depends(get_store),
):
    return task_service.list_tasks(
        store,
        completed=filters.completed,
        priority=filters.priority,
        q=filters.q,
        skip=page["skip"],
        limit=page["limit"],
    )


@router.get("/search", response_model=SearchResults)
def search_tasks(q: str, store: TaskStore = Depends(get_store)):
    return task_service.search_tasks(store, q)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task: dict = Depends(get_task_or_404)):
    return task


@router.post(
    "",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_token)],
)
def create_task(
    payload: TaskCreate,
    store: TaskStore = Depends(get_store),
    project_store: ProjectStore = Depends(get_project_store),
):
    return task_service.create_task(store, project_store, payload)



@router.put(
    "/{task_id}", response_model=TaskOut, dependencies=[Depends(require_token)]
)
def replace_task(
    payload: TaskReplace,
    task: dict = Depends(get_task_or_404),
    store: TaskStore = Depends(get_store),
):
    return task_service.replace_task(store, task, payload)


@router.patch(
    "/{task_id}", response_model=TaskOut, dependencies=[Depends(require_token)]
)
def update_task(
    payload: TaskUpdate,
    task: dict = Depends(get_task_or_404),
    store: TaskStore = Depends(get_store),
    project_store: ProjectStore = Depends(get_project_store),
):
    return task_service.update_task(store, project_store, task, payload)

def update_task(
    payload: TaskUpdate,
    task: dict = Depends(get_task_or_404),
    store: TaskStore = Depends(get_store),
):
    return task_service.update_task(store, task, payload)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_task(
    task: dict = Depends(get_task_or_404), store: TaskStore = Depends(get_store)
):
    task_service.delete_task(store, task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
