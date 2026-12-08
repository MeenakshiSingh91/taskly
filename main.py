from fastapi import FastAPI

app = FastAPI(
    title="Taskly",
    description="A task management API, built one day at a time.",
    version="0.1.0",
)


@app.get("/")
def read_root():
    return {"app": "Taskly", "status": "ok", "version": "0.1.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy", "checks": {"api": "ok"}}
