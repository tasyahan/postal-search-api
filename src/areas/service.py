
from sqlalchemy.orm import Session

from src.areas.repository import (
    search_areas_repository
)


def search_areas(
    db: Session,
    q: str,
    page: int = 1
):
    return search_areas_repository(
        db=db,
        q=q,
        page=page
    )