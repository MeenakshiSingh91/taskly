from sqlalchemy import text

from app.db import engine

with engine.connect() as connection:
    result = connection.execute(text("SELECT VERSION()"))
    print("MySQL version:", result.scalar_one())

    result = connection.execute(text("SELECT COUNT(*) FROM tasks"))
    print("Tasks in table:", result.scalar_one())
