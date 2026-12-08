from fastapi import FastAPI, HTTPException, Query, status

app = FastAPI(
    title="Taskly",
    description="A task management API, built one day at a time.",
    version="0.2.0",
)

tasks = [
    {"id": 1, "title": "Buy milk", "description": "Semi-skimmed", "completed": False},
    {"id": 2, "title": "Write report", "description": "Q3 numbers", "completed": True},
    {"id": 3, "title": "Call dentist", "description": None, "completed": False},
]
next_id = 4


def find_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


@app.get("/")
def read_root():
    return {"app": "Taskly", "status": "ok", "version": "0.2.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy", "checks": {"api": "ok"}}


@app.get("/tasks")
def list_tasks(
    completed: bool | None = None,
    skip: int = 0,
    limit: int = Query(default=10, ge=1, le=100),
):
    results = tasks
    if completed is not None:
        results = [t for t in results if t["completed"] == completed]
    return results[skip : skip + limit]


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task


@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(payload: dict):
    global next_id
    task = {
        "id": next_id,
        "title": payload["title"],
        "description": payload.get("description"),
        "completed": payload.get("completed", False),
    }
    tasks.append(task)
    next_id += 1
    return task


@app.put("/tasks/{task_id}")
def replace_task(task_id: int, payload: dict):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    task["title"] = payload["title"]
    task["description"] = payload.get("description")
    task["completed"] = payload.get("completed", False)
    return task


@app.patch("/tasks/{task_id}")
def update_task(task_id: int, payload: dict):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    for field in ("title", "description", "completed"):
        if field in payload:
            task[field] = payload[field]
    return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    tasks.remove(task)
    return None
