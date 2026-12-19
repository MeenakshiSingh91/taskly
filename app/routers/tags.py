from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.dependencies import (
    get_db,
    get_tag_or_404,
    pagination_params,
    require_admin,
    require_token,
)
from app.models.tag import Tag
from app.schemas.tag import TagCreate, TagOut
from app.services import tag_service

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("", response_model=list[TagOut])
def list_tags(
    page: dict = Depends(pagination_params),
    db: Session = Depends(get_db),
):
    return tag_service.list_tags(db, skip=page["skip"], limit=page["limit"])


@router.post(
    "",
    response_model=TagOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_token)],
)
def create_tag(payload: TagCreate, db: Session = Depends(get_db)):
    return tag_service.create_tag(db, payload)


@router.delete(
    "/{tag_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_tag(tag: Tag = Depends(get_tag_or_404), db: Session = Depends(get_db)):
    tag_service.delete_tag(db, tag)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
