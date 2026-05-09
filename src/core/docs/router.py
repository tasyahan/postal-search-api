from fastapi import APIRouter

from fastapi.responses import RedirectResponse

from fastapi.openapi.docs import (
    get_swagger_ui_html
)


router = APIRouter()


@router.get(
    "/",
    include_in_schema=False
)
def root():
    return RedirectResponse(
        url="/docs"
    )


@router.get(
    "/docs",
    include_in_schema=False
)
def custom_swagger_ui():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="Postal Search API - Swagger UI"
    )