"""Structured JSON logging with sensitive-field redaction."""

import json
import logging
from datetime import UTC, datetime
from typing import Any

_REDACTED_KEYS = frozenset(
    {
        "authorization",
        "cookie",
        "password",
        "token",
        "access_token",
        "refresh_token",
        "api_key",
        "gemini_api_key",
        "openai_api_key",
        "supabase_service_role_key",
        "usda_fdc_api_key",
        "image_bytes",
        "photo",
    }
)


def redact_sensitive(data: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of log context with sensitive keys masked."""
    sanitized: dict[str, Any] = {}
    for key, value in data.items():
        if key.lower() in _REDACTED_KEYS:
            sanitized[key] = "[REDACTED]"
        elif isinstance(value, dict):
            sanitized[key] = redact_sensitive(value)
        else:
            sanitized[key] = value
    return sanitized


class JsonFormatter(logging.Formatter):
    """Formats log records as single-line JSON without leaking secrets."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        request_id = getattr(record, "request_id", None)
        if request_id:
            payload["request_id"] = request_id
        extra_context = getattr(record, "context", None)
        if isinstance(extra_context, dict):
            payload["context"] = redact_sensitive(extra_context)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(level: str = "INFO") -> None:
    """Configure root application logging with structured JSON output."""
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level.upper())
