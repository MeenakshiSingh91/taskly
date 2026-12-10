from app.core.exceptions import ConflictError, UnprocessableError
from app.schemas.task import Priority, TaskCreate, TaskReplace, TaskUpdate
from app.store import ProjectStore, TaskStore
from datetime import datetime,timezone

def _ensure_title_is_free(store: TaskStore, title: str, skip_id: int | None = None) -> None:
    for existing in store.rows:
        if existing["id"] == skip_id:
            continue
        if existing["title"].lower() == title.lower():
            raise ConflictError(f"A task titled '{title}' already exists")
def _ensure_project_exists(store: ProjectStore, project_id: int | None) -> None:
    if project_id is None:
        return
    if store.get(project_id) is None:
        raise UnprocessableError(f"Project {project_id} does not exist")


def list_tasks(
    store: TaskStore,
    *,
    completed: bool | None = None,
    priority: Priority | None = None,
    q: str | None = None,
    project_id: int | None = None,
    skip: int = 0,
    limit: int = 10,
) -> list[dict]:
    results = store.rows
    if project_id is not None:
        results = [t for t in results if t.get("project_id") == project_id]
    if completed is not None:
        results = [t for t in results if t["completed"] == completed]
    if priority is not None:
        results = [t for t in results if t["priority"] == priority.value]
    if q is not None:
        needle = q.lower()
        results = [t for t in results if needle in t["title"].lower()]
    return results[skip : skip + limit]



def search_tasks(store: TaskStore, q: str) -> dict:
    matches = [t for t in store.rows if q.lower() in t["title"].lower()]
    return {"query": q, "count": len(matches), "results": matches}


def create_task(
    store: TaskStore, project_store: ProjectStore, payload: TaskCreate
) -> dict:
    _ensure_title_is_free(store, payload.title)
    _ensure_project_exists(project_store, payload.project_id)
    task = payload.model_dump()
    task["completed"] = False
    task["created_at"] = datetime.now(timezone.utc)
    task["internal_note"] = ""
    return store.add(task)



def replace_task(store: TaskStore, task: dict, payload: TaskReplace) -> dict:
    _ensure_title_is_free(store, payload.title, skip_id=task["id"])
    task.update(payload.model_dump())
    return task


def update_task(
    store: TaskStore, project_store: ProjectStore, task: dict, payload: TaskUpdate
) -> dict:
    updates = payload.model_dump(exclude_unset=True)
    if "title" in updates:
        _ensure_title_is_free(store, updates["title"], skip_id=task["id"])
    if "project_id" in updates:
        _ensure_project_exists(project_store, updates["project_id"])
    task.update(updates)
    return task



def delete_task(store: TaskStore, task: dict) -> None:
    store.remove(task)
