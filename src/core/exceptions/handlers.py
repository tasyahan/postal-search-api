from fastapi import Request

from fastapi.responses import JSONResponse

from fastapi.exceptions import RequestValidationError

from starlette.exceptions import (
    HTTPException as StarletteHTTPException
)

from slowapi.errors import RateLimitExceeded


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException
):
    headers = {}

    if exc.status_code == 401:
        headers["WWW-Authenticate"] = "Bearer"

    return JSONResponse(
        status_code=exc.status_code,
        content={"message": exc.detail},
        headers=headers if headers else None
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    errors = exc.errors()

    error_msgs = []

    for err in errors:
        loc = ".".join(
            str(part)
            for part in err.get("loc", [])
            if part not in ("body", "query", "path")
        )

        msg = err.get("msg", "")

        if loc:
            error_msgs.append(f"{loc}: {msg}")
        else:
            error_msgs.append(msg)

    return JSONResponse(
        status_code=422,
        content={
            "message": (
                "Validation error: "
                + ", ".join(error_msgs)
            )
        }
    )


async def rate_limit_exception_handler(
    request: Request,
    exc: RateLimitExceeded
):
    return JSONResponse(
        status_code=429,
        content={
            "message": (
                "Rate limit exceeded. "
                "You can only make 10 requests per 10 seconds. "
                "Please slow down and try again."
            )
        },
        headers={
            "Retry-After": "10"
        }
    )


async def generic_exception_handler(
    request: Request,
    exc: Exception
):
    print(f"[Unhandled Error] {type(exc).__name__}: {exc}")

    return JSONResponse(
        status_code=500,
        content={
            "message": "Internal server error. Please try again later."
        }
    )