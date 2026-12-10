from datetime import datetime, timezone

from app.core.exceptions import ConflictError
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.store import ProjectStore


def _ensure_name_is_free(
    store: ProjectStore, name: str, skip_id: int | None = None
) -> None:
    for existing in store.rows:
        if existing["id"] == skip_id:
            continue
        if existing["name"].lower() == name.lower():
            raise ConflictError(f"A project named '{name}' already exists")


def list_projects(store: ProjectStore, *, skip: int = 0, limit: int = 10) -> list[dict]:
    return store.rows[skip : skip + limit]


def create_project(store: ProjectStore, payload: ProjectCreate) -> dict:
    _ensure_name_is_free(store, payload.name)
    project = payload.model_dump()
    project["created_at"] = datetime.now(timezone.utc)
    return store.add(project)


def update_project(
    store: ProjectStore, project: dict, payload: ProjectUpdate
) -> dict:
    updates = payload.model_dump(exclude_unset=True)
    if "name" in updates:
        _ensure_name_is_free(store, updates["name"], skip_id=project["id"])
    project.update(updates)
    return project


def delete_project(store: ProjectStore, project: dict) -> None:
    store.remove(project)
