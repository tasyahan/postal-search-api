import time

from fastapi import FastAPI

from fastapi.exceptions import (
    RequestValidationError
)

from starlette.requests import Request

from starlette.exceptions import (
    HTTPException as StarletteHTTPException
)

from slowapi.errors import (
    RateLimitExceeded
)

from slowapi.middleware import (
    SlowAPIMiddleware
)

from src.core.limiter import limiter

from src.core.docs.middleware import (
    DocsAuthMiddleware
)

from src.core.docs.router import (
    router as docs_router
)

from src.core.exceptions.handlers import (
    http_exception_handler,
    validation_exception_handler,
    rate_limit_exception_handler,
    generic_exception_handler
)

from src.auth.router import (
    router as auth_router
)

from src.areas.router import (
    router as areas_router
)


app = FastAPI(
    title="Postal Search API",
    version="1.0.0",
    description=(
        "REST API for searching Indonesian "
        "postal address data."
    ),
    docs_url=None,
    redoc_url=None
)

app.state.limiter = limiter

app.add_middleware(
    SlowAPIMiddleware
)

app.add_middleware(
    DocsAuthMiddleware
)


@app.middleware("http")
async def log_request_time(
    request: Request,
    call_next
):
    start_time = time.perf_counter()

    response = await call_next(request)

    process_time = (
        time.perf_counter() - start_time
    ) * 1000

    response.headers[
        "X-Process-Time"
    ] = f"{process_time:.2f} ms"

    print(
        f"{request.method} "
        f"{request.url.path} "
        f"Status: {response.status_code} "
        f"Time: {process_time:.2f} ms"
    )

    return response


app.add_exception_handler(
    StarletteHTTPException,
    http_exception_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.add_exception_handler(
    RateLimitExceeded,
    rate_limit_exception_handler
)

app.add_exception_handler(
    Exception,
    generic_exception_handler
)

app.include_router(
    docs_router
)

app.include_router(
    auth_router
)

app.include_router(
    areas_router
)


@app.get(
    "/health",
    tags=["Health"]
)
def health_check():
    return {
        "message": "healthy"
    }