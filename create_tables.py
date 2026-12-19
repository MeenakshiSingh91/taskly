from app import models  # noqa: F401 — ye saare models Base ke saath register kar deta hai
from app.db import Base, engine

Base.metadata.create_all(bind=engine)
print("create_all done")
