from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session
from app.models.task import Task

from app.services import tag_service, task_service



from app.dependencies import (
    TaskFilters,
    get_db,
    get_tag_or_404,
    get_task_or_404,
    pagination_params,
    require_admin,
    require_token,
)
from app.models.tag import Tag
from app.models.task import Task

from app.schemas.task import (
    SearchResults,
    TaskCreate,
    TaskOut,
    TaskReplace,
    TaskUpdate,
)
from app.services import task_service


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
):
    return task_service.update_task(db, task, payload)

@router.post(
    "/{task_id}/tags/{tag_id}",
    response_model=TaskOut,
    dependencies=[Depends(require_token)],
)
def attach_tag(
    task: Task = Depends(get_task_or_404),
    tag: Tag = Depends(get_tag_or_404),
    db: Session = Depends(get_db),
):
    return tag_service.attach_tag(db, task, tag)


@router.delete(
    "/{task_id}/tags/{tag_id}",
    response_model=TaskOut,
    dependencies=[Depends(require_token)],
)
def detach_tag(
    task: Task = Depends(get_task_or_404),
    tag: Tag = Depends(get_tag_or_404),
    db: Session = Depends(get_db),
):
    return tag_service.detach_tag(db, task, tag)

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
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    return task_service.create_task(db, payload)
