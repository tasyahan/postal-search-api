import base64
import secrets

from starlette.middleware.base import (
    BaseHTTPMiddleware
)

from starlette.requests import Request

from starlette.responses import Response

from src.core.docs.config import (
    DOCS_USERNAME,
    DOCS_PASSWORD
)


class DocsAuthMiddleware(
    BaseHTTPMiddleware
):

    async def dispatch(
        self,
        request: Request,
        call_next
    ):

        path = request.url.path

        if (
            path.startswith("/docs")
            or
            path.startswith("/openapi.json")
        ):

            auth_header = request.headers.get(
                "Authorization"
            )

            if not auth_header:

                return Response(
                    status_code=401,
                    headers={
                        "WWW-Authenticate": "Basic"
                    }
                )

            try:

                scheme, credentials = (
                    auth_header.split()
                )

                if scheme.lower() != "basic":

                    raise ValueError()

                decoded = base64.b64decode(
                    credentials
                ).decode("utf-8")

                username, password = (
                    decoded.split(":")
                )

            except Exception:

                return Response(
                    status_code=401,
                    headers={
                        "WWW-Authenticate": "Basic"
                    }
                )

            valid_username = (
                secrets.compare_digest(
                    username,
                    DOCS_USERNAME
                )
            )

            valid_password = (
                secrets.compare_digest(
                    password,
                    DOCS_PASSWORD
                )
            )

            if not (
                valid_username
                and
                valid_password
            ):

                return Response(
                    status_code=401,
                    headers={
                        "WWW-Authenticate": "Basic"
                    }
                )

        response = await call_next(
            request
        )

        return response