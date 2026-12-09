from fastapi import Query

from app.core.config import settings


def pagination_params(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(
        default=settings.default_page_size, ge=1, le=settings.max_page_size
    ),
) -> dict:
    return {"skip": skip, "limit": limit}
