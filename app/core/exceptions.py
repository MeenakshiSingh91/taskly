from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.db import engine


class TasklyError(Exception):
    """Every error Taskly raises on purpose inherits from this."""

    status_code = 500
    code = "internal_error"
    message = "Something went wrong."

    def __init__(self, message: str | None = None):
        if message is not None:
            self.message = message
        super().__init__(self.message)


class NotFoundError(TasklyError):
    status_code = 404
    code = "not_found"
    message = "Resource not found."

class UnauthorizedError(TasklyError):
    status_code = 401
    code = "unauthorized"
    message = "You are not allowed to do that."
class UnprocessableError(TasklyError):
    status_code = 422
    code = "unprocessable"
    message = "The request could not be processed."


class ConflictError(TasklyError):
    status_code = 409
    code = "conflict"
    message = "This resource already exists."


STATUS_CODES = {
    409: "conflict",

    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    422: "validation_error",
}


def error_response(
    status_code: int,
    code: str,
    message: str,
    details: list | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message, "details": details or []}},
    )


async def taskly_error_handler(request: Request, exc: TasklyError) -> JSONResponse:
    return error_response(exc.status_code, exc.code, exc.message)


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    details = []
    for error in exc.errors():
        location = [str(part) for part in error["loc"]]
        field = ".".join(location[1:]) or (location[0] if location else "body")
        details.append({"field": field, "message": error["msg"]})
    return error_response(
        422, "validation_error", "The data you sent is not valid.", details
    )


async def http_error_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    code = STATUS_CODES.get(exc.status_code, "http_error")
    return error_response(exc.status_code, code, str(exc.detail))


async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    return error_response(500, "internal_error", "Something went wrong on our side.")
