from typing import Any, Dict, List, Optional, TypeVar
import json
import logging

from fastapi import Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from fastapi import FastAPI
from pydantic import BaseModel

logger = logging.getLogger(__name__)

T = TypeVar("T")
U = TypeVar("U")


class BaseResponse(BaseModel):
    code: str
    message: str


class SuccessResponse(BaseResponse):
    data: Optional[Any] = None


class AppException(Exception):
    """Application-level exception used both for batch operations and HTTP errors."""

    def __init__(
        self,
        code: str,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        http_status: int = 400,
    ):
        self.code = code
        self.message = message
        self.context = context or {}
        self.http_status = http_status
        super().__init__(message)


class CollectedError(BaseModel):
    code: str
    message: str
    context: Optional[Dict[str, Any]] = None


class BatchResult(BaseModel):
    results: List[Dict[str, Any]]
    errors: List[CollectedError]


def make_success_response(data: Any, code: str = "SUCCESS", message: str = "ok") -> SuccessResponse:
    return SuccessResponse(code=code, message=message, data=data)


class SuccessResponseRoute(APIRoute):
    def get_route_handler(self):
        original_route_handler = super().get_route_handler()

        async def custom_route_handler(request: Request) -> Response:
            response: Response = await original_route_handler(request)

            # Only wrap successful JSON-like responses
            if response.status_code >= 400:
                return response
            try:
                raw_body = response.body
                payload = json.loads(raw_body)
            except Exception:
                return response

            # If already in {code, ...} envelope (e.g. errors), do not re-wrap
            if isinstance(payload, dict) and "code" in payload:
                return response

            wrapped = make_success_response(payload)
            # Do not copy Content-Length so the new response sets it from the wrapped body
            headers = {k: v for k, v in response.headers.items() if k.lower() != "content-length"}
            return JSONResponse(
                status_code=response.status_code,
                content=wrapped.model_dump(),
                headers=headers,
            )

        return custom_route_handler


def _get_validation_errors(exc: RequestValidationError) -> list:
    raw = getattr(exc, "errors", None)
    if callable(raw):
        return raw() or []
    return raw if isinstance(raw, list) else []


def _validation_error_message(exc: RequestValidationError) -> str:
    errors = _get_validation_errors(exc)
    if not errors:
        return "Request validation failed"
    first = errors[0]
    loc = first.get("loc", [])
    msg = first.get("msg", "invalid")
    loc_str = ".".join(str(x) for x in loc if x != "body")
    if loc_str:
        return f"{msg}: {loc_str}"
    return msg


def _error_payload(code: str, message: str, *, details: Optional[Dict[str, Any]] = None) -> dict:
    return ErrorResponse(code=code, message=message, details=details).model_dump(exclude_none=True)


def setup_exception_handler(app: FastAPI) -> None:
    @app.add_exception_handler(AppException)
    def app_exception_handler(_, exc: AppException) -> JSONResponse:
        return JSONResponse(status_code=exc.http_status, content=_error_payload(exc.code, exc.message, details={"context": exc.context} if exc.context else None))
    
    @app.add_exception_handler(RequestValidationError)
    def validation_exception_handler(_, exc: RequestValidationError) -> JSONResponse:
        message = _validation_error_message(exc)
        return JSONResponse(status_code=422, content=_error_payload("VALIDATION_ERROR", message, details={"errors": _get_validation_errors(exc)}))

    @app.add_exception_handler(Exception)
    def unhandled_exception_handler(_, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=500, content=_error_payload("INTERNAL_ERROR", "Internal server error"))



async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    message = _validation_error_message(exc)
    logger.warning(
        "RequestValidationError: %s",
        message,
        exc_info=True,
    )
    return JSONResponse(
        status_code=422,
        content=_error_payload(
            "VALIDATION_ERROR",
            message,
            details={"errors": _get_validation_errors(exc)},
        ),
    )


async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception(
        "Unhandled exception: %s",
        exc,
    )
    return JSONResponse(
        status_code=500,
        content=_error_payload("INTERNAL_ERROR", "Internal server error"),
    )

