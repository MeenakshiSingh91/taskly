from app.db import Base, engine
from app.models.task import Task  # noqa: F401 — import karne se model Base ke saath register hota hai

Base.metadata.create_all(bind=engine)
print("create_all done")
