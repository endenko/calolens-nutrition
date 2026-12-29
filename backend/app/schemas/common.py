"""Shared API response envelopes."""

from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Liveness probe response."""

    status: Literal["ok"] = "ok"
    service: str
    version: str
    environment: str


class ReadyResponse(BaseModel):
    """Readiness probe response reporting configured integrations honestly."""

    status: Literal["ready", "degraded"]
    checks: dict[str, str] = Field(default_factory=dict)


class PaginationMeta(BaseModel):
    """Standard pagination metadata."""

    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)
    total_items: int = Field(ge=0)
    total_pages: int = Field(ge=0)


class ErrorDetail(BaseModel):
    """Structured error payload."""

    code: str
    message: str
    request_id: str | None = None
    details: dict[str, str | int | float | bool | None] | None = None


class ErrorResponse(BaseModel):
    """Top-level consistent error response envelope."""

    error: ErrorDetail
