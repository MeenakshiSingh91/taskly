from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


from app.core.config import settings

engine = create_engine(
    settings.database_url,
    echo=settings.debug,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=1800,
)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    """Har table class isi se inherit karegi."""
