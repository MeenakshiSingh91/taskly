from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session
from app.dependencies import (
    get_project_or_404,
    get_project_store,
    get_db,
    pagination_params,
    require_admin,
    require_token,
)
from app.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate
from app.schemas.task import TaskOut
from app.services import project_service, task_service
from app.store import ProjectStore


router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ProjectOut])
def list_projects(
    page: dict = Depends(pagination_params),
    store: ProjectStore = Depends(get_project_store),
):
    return project_service.list_projects(
        store, skip=page["skip"], limit=page["limit"]
    )


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project: dict = Depends(get_project_or_404)):
    return project

@router.get("/{project_id}/tasks", response_model=list[TaskOut])
def list_project_tasks(
    project: dict = Depends(get_project_or_404),
    page: dict = Depends(pagination_params),
    db: Session = Depends(get_db),
):
    return task_service.list_tasks(
        db,
        project_id=project["id"],
        skip=page["skip"],
        limit=page["limit"],
    )


@router.post(
    "",
    response_model=ProjectOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_token)],
)
def create_project(
    payload: ProjectCreate, store: ProjectStore = Depends(get_project_store)
):
    return project_service.create_project(store, payload)


@router.patch(
    "/{project_id}", response_model=ProjectOut, dependencies=[Depends(require_token)]
)
def update_project(
    payload: ProjectUpdate,
    project: dict = Depends(get_project_or_404),
    store: ProjectStore = Depends(get_project_store),
):
    return project_service.update_project(store, project, payload)


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_project(
    project: dict = Depends(get_project_or_404),
    store: ProjectStore = Depends(get_project_store),
):
    project_service.delete_project(store, project)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
