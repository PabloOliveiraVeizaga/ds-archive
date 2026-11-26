"""Hardening for a local server that browsers on the same machine can still reach.

Host header: handled by Starlette's TrustedHostMiddleware (DNS rebinding).
This module adds the mutating-request guard: allowed Origin + JSON bodies only,
which blocks cross-site form posts.
"""

from __future__ import annotations

from starlette.types import ASGIApp, Receive, Scope, Send

from app.errors import ErrorCode, error_response

MUTATING = {"POST", "PUT", "PATCH", "DELETE"}


class MutationGuardMiddleware:
    def __init__(self, app: ASGIApp, allowed_origins: tuple[str, ...]) -> None:
        self.app = app
        self.allowed = set(allowed_origins)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["method"] not in MUTATING:
            await self.app(scope, receive, send)
            return

        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        if headers.get("origin") not in self.allowed:
            await error_response(ErrorCode.FORBIDDEN_ORIGIN)(scope, receive, send)
            return

        has_body = headers.get("content-length", "0") not in ("", "0") or (
            "transfer-encoding" in headers
        )
        content_type = headers.get("content-type", "").split(";")[0].strip().lower()
        if has_body and content_type != "application/json":
            await error_response(ErrorCode.UNSUPPORTED_MEDIA_TYPE)(scope, receive, send)
            return

        await self.app(scope, receive, send)
