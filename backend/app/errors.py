"""One error shape for the whole API: {"error": {"code", "message", "details"}}."""

from __future__ import annotations

import logging
import uuid
from enum import StrEnum
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

log = logging.getLogger("ds_archive")


class ErrorCode(StrEnum):
    DEVICE_NOT_FOUND = "device_not_found"
    DEVICE_UNMOUNTED = "device_unmounted"
    DEVICE_IO_ERROR = "device_io_error"
    INVALID_ROM = "invalid_rom"
    PROVIDER_UNAVAILABLE = "provider_unavailable"
    PROVIDER_QUOTA_EXHAUSTED = "provider_quota_exhausted"
    MATCH_AMBIGUOUS = "match_ambiguous"
    VALIDATION_ERROR = "validation_error"
    CONFLICT = "conflict"
    # generic
    NOT_FOUND = "not_found"
    FORBIDDEN_ORIGIN = "forbidden_origin"
    UNSUPPORTED_MEDIA_TYPE = "unsupported_media_type"
    DATABASE_UNAVAILABLE = "database_unavailable"
    INTERNAL_ERROR = "internal_error"


# Each code maps to an HTTP status and a user-readable default message.
STATUS: dict[ErrorCode, int] = {
    ErrorCode.DEVICE_NOT_FOUND: 404,
    ErrorCode.DEVICE_UNMOUNTED: 409,
    ErrorCode.DEVICE_IO_ERROR: 502,
    ErrorCode.INVALID_ROM: 422,
    ErrorCode.PROVIDER_UNAVAILABLE: 503,
    ErrorCode.PROVIDER_QUOTA_EXHAUSTED: 429,
    ErrorCode.MATCH_AMBIGUOUS: 409,
    ErrorCode.VALIDATION_ERROR: 422,
    ErrorCode.CONFLICT: 409,
    ErrorCode.NOT_FOUND: 404,
    ErrorCode.FORBIDDEN_ORIGIN: 403,
    ErrorCode.UNSUPPORTED_MEDIA_TYPE: 415,
    ErrorCode.DATABASE_UNAVAILABLE: 503,
    ErrorCode.INTERNAL_ERROR: 500,
}

MESSAGES: dict[ErrorCode, str] = {
    ErrorCode.DEVICE_NOT_FOUND: "The device was not found.",
    ErrorCode.DEVICE_UNMOUNTED: "The device is connected but not mounted.",
    ErrorCode.DEVICE_IO_ERROR: "Reading from the device failed.",
    ErrorCode.INVALID_ROM: "This file is not a valid DS ROM.",
    ErrorCode.PROVIDER_UNAVAILABLE: "A metadata provider is unavailable right now.",
    ErrorCode.PROVIDER_QUOTA_EXHAUSTED: "A metadata provider's quota is exhausted.",
    ErrorCode.MATCH_AMBIGUOUS: "More than one match was found.",
    ErrorCode.VALIDATION_ERROR: "The request is not valid.",
    ErrorCode.CONFLICT: "The request conflicts with the current state.",
    ErrorCode.NOT_FOUND: "Not found.",
    ErrorCode.FORBIDDEN_ORIGIN: "Requests from this origin are not allowed.",
    ErrorCode.UNSUPPORTED_MEDIA_TYPE: "Request bodies must be JSON.",
    ErrorCode.DATABASE_UNAVAILABLE: "The library database is unavailable.",
    ErrorCode.INTERNAL_ERROR: "Something went wrong on the server.",
}


class AppError(Exception):
    def __init__(
        self, code: ErrorCode, message: str | None = None, details: dict[str, Any] | None = None
    ) -> None:
        self.code = code
        self.message = message or MESSAGES[code]
        self.details = details or {}
        super().__init__(self.message)

    @property
    def status_code(self) -> int:
        return STATUS[self.code]


def error_body(
    code: ErrorCode, message: str, details: dict[str, Any] | None = None
) -> dict[str, Any]:
    return {"error": {"code": code.value, "message": message, "details": details or {}}}


def error_response(
    code: ErrorCode, message: str | None = None, details: dict[str, Any] | None = None
) -> JSONResponse:
    return JSONResponse(
        error_body(code, message or MESSAGES[code], details), status_code=STATUS[code]
    )


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(_: Request, exc: AppError) -> JSONResponse:
        return error_response(exc.code, exc.message, exc.details)

    @app.exception_handler(RequestValidationError)
    async def _validation(_: Request, exc: RequestValidationError) -> JSONResponse:
        problems = [
            {"loc": [str(p) for p in e["loc"]], "msg": e["msg"], "type": e["type"]}
            for e in exc.errors()
        ]
        return error_response(ErrorCode.VALIDATION_ERROR, details={"errors": problems})

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        if exc.status_code == 404:
            return error_response(ErrorCode.NOT_FOUND)
        if exc.status_code == 405:
            return JSONResponse(
                error_body(ErrorCode.VALIDATION_ERROR, "Method not allowed."), status_code=405
            )
        return error_response(ErrorCode.INTERNAL_ERROR, str(exc.detail))

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, exc: Exception) -> JSONResponse:
        request_id = uuid.uuid4().hex[:12]
        # Log the traceback with a request id; never echo it (or any secret) to the client.
        log.error(
            "unhandled error request_id=%s path=%s", request_id, request.url.path, exc_info=exc
        )
        return error_response(ErrorCode.INTERNAL_ERROR, details={"request_id": request_id})
