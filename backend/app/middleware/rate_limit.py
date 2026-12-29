"""In-memory sliding-window rate limiting middleware returning structured 429 errors."""

from __future__ import annotations

import math
import time
from collections import defaultdict, deque
from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.schemas.common import ErrorDetail, ErrorResponse

_EXEMPT_PATHS = frozenset({"/health", "/ready", "/docs", "/redoc", "/api/v1/openapi.json"})


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Per-client sliding-window rate limiter respecting configured requests/minute."""

    def __init__(self, app: Callable[..., Awaitable[Response]], *, limit_per_minute: int = 60):
        super().__init__(app)
        self.limit_per_minute = max(1, limit_per_minute)
        self._window_seconds = 60.0
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def _client_key(self, request: Request) -> str:
        user_hdr = request.headers.get("X-Test-User-Id")
        if user_hdr:
            return f"user:{user_hdr}"
        client = request.client.host if request.client else "unknown"
        return f"ip:{client}"

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if request.url.path in _EXEMPT_PATHS:
            return await call_next(request)

        now = time.monotonic()
        cutoff = now - self._window_seconds
        key = self._client_key(request)
        bucket = self._hits[key]
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()

        if len(bucket) >= self.limit_per_minute:
            retry_after = max(1, math.ceil(self._window_seconds - (now - bucket[0])))
            request_id = getattr(request.state, "request_id", None)
            body = ErrorResponse(
                error=ErrorDetail(
                    code="RATE_LIMIT_EXCEEDED",
                    message=(
                        f"Rate limit exceeded ({self.limit_per_minute} requests/minute). "
                        f"Retry after {retry_after}s."
                    ),
                    request_id=request_id,
                    details={"retry_after_seconds": retry_after},
                )
            )
            return JSONResponse(
                status_code=429,
                content=body.model_dump(mode="json"),
                headers={
                    "Retry-After": str(retry_after),
                    **({"X-Request-ID": request_id} if request_id else {}),
                },
            )

        bucket.append(now)
        return await call_next(request)
