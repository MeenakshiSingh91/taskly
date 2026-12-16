from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session
from app.models.task import Task



from app.dependencies import (
    TaskFilters,
    get_db,
    get_project_store,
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
from app.services import task_service
from app.store import ProjectStore

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskOut])
def list_tasks(
    filters: TaskFilters = Depends(),
    page: dict = Depends(pagination_params),
    db: Session = Depends(get_db),
):
    return task_service.list_tasks(
        db,
        completed=filters.completed,
        priority=filters.priority,
        q=filters.q,
        skip=page["skip"],
        limit=page["limit"],
    )


@router.get("/search", response_model=SearchResults)
def search_tasks(q: str, db: Session = Depends(get_db)):
    return task_service.search_tasks(db, q)



@router.get("/{task_id}", response_model=TaskOut)
def get_task(task: Task = Depends(get_task_or_404)):
    return task


@router.post(
    "",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_token)],
)


def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    project_store: ProjectStore = Depends(get_project_store),
):
    return task_service.create_task(db, project_store, payload)

@router.put(
    "/{task_id}", response_model=TaskOut, dependencies=[Depends(require_token)]
)
def replace_task(
    payload: TaskReplace,
    task: Task = Depends(get_task_or_404),
    db: Session = Depends(get_db),
):
    return task_service.replace_task(db, task, payload)


@router.patch(
    "/{task_id}", response_model=TaskOut, dependencies=[Depends(require_token)]
)
def update_task(
    payload: TaskUpdate,
    task: Task = Depends(get_task_or_404),
    db: Session = Depends(get_db),
    project_store: ProjectStore = Depends(get_project_store),
):
    return task_service.update_task(db, project_store, task, payload)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_task(
    task: Task = Depends(get_task_or_404), db: Session = Depends(get_db)
):
    task_service.delete_task(db, task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
