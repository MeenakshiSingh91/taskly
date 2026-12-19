
from fastapi import APIRouter, Depends, status,Response

from sqlalchemy.orm import Session

from app.dependencies import (
    get_db,
    get_project_or_404,
    pagination_params,
    require_admin,
    require_token,
)
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate
from app.schemas.task import TaskOut
from app.services import project_service, task_service


router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ProjectOut])
def list_projects(
    page: dict = Depends(pagination_params),
    db: Session = Depends(get_db),
):
    return project_service.list_projects(db, skip=page["skip"], limit=page["limit"])


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project: Project = Depends(get_project_or_404)):
    return project


@router.get("/{project_id}/tasks", response_model=list[TaskOut])
def list_project_tasks(
    project: Project = Depends(get_project_or_404),
    page: dict = Depends(pagination_params),
    db: Session = Depends(get_db),
):
    return task_service.list_tasks(
        db,
        project_id=project.id,
        skip=page["skip"],
        limit=page["limit"],
    )

@router.post(
    "",
    response_model=ProjectOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_token)],
)

def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    return project_service.create_project(db, payload)

@router.patch(
    "/{project_id}", response_model=ProjectOut, dependencies=[Depends(require_token)]
)
def update_project(
    payload: ProjectUpdate,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
):
    return project_service.update_project(db, project, payload)

@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_project(
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
):
    project_service.delete_project(db, project)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
