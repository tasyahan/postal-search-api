from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Request,
    status
)

from sqlalchemy.orm import Session

from src.database.session import get_db

from src.auth.dependencies import (
    get_current_user
)

from src.areas.schemas import (
    SearchResponse
)

from src.areas.service import (
    search_areas
)

from src.core.limiter import limiter


router = APIRouter(
    prefix="/areas",
    tags=["Areas"]
)


@router.get(
    "/search",
    response_model=SearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Search Indonesian areas",
    description=(
        "Search Indonesian "
        "province, city, district, "
        "subdistrict, and postal code."
    )
)
@limiter.limit("10/10seconds")
def search_area(
    request: Request,

    q: str = Query(
        ...,
        min_length=1,
        max_length=100,
        description=(
            "Search keyword"
        )
    ),

    page: int = Query(
        1,
        ge=1,
        description="Page number"
    ),

    db: Session = Depends(get_db),

    current_user=Depends(
        get_current_user
    )
):
    result = search_areas(
        db=db,
        q=q,
        page=page
    )

    if not result["data"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                f"No areas found "
                f"for query '{q}'"
            )
        )

    return result