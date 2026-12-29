"""FastAPI application factory for CaloLens."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import __version__
from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.request_id import RequestIdMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.schemas.common import HealthResponse, ReadyResponse


def create_app() -> FastAPI:
    """Create and configure the CaloLens FastAPI application."""
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        description=(
            "Backend API for CaloLens — AI-powered Vietnamese food recognition, "
            "portion estimation, and deterministic nutrition tracking."
        ),
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RateLimitMiddleware, limit_per_minute=settings.rate_limit_per_minute)
    app.add_middleware(RequestIdMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)

    @app.get("/health", response_model=HealthResponse, tags=["system"])
    async def health() -> HealthResponse:
        return HealthResponse(
            service=settings.app_name,
            version=__version__,
            environment=settings.app_env,
        )

    @app.get("/ready", response_model=ReadyResponse, tags=["system"])
    async def ready() -> ReadyResponse:
        from app.services.vlm_providers import get_recognition_provider

        supabase_configured = bool(settings.supabase_url and settings.supabase_anon_key)
        provider = get_recognition_provider(settings)
        ai_configured = provider.provider_name != "unconfigured"
        checks = {
            "nutrition_engine": "ok",
            "supabase": "configured" if supabase_configured else "not_configured",
            "ai_vlm_provider": (
                f"configured:{provider.provider_name}:{provider.model_version}"
                if ai_configured
                else "not_configured"
            ),
            "ai_model_version": provider.model_version,
        }
        status = "ready" if supabase_configured and ai_configured else "degraded"
        return ReadyResponse(status=status, checks=checks)

    app.include_router(api_v1_router, prefix=settings.api_v1_prefix)

    # Support both monorepo layout (<repo>/apps/admin) and container layout (/app/admin)
    candidate_dirs = [
        Path(__file__).resolve().parents[2] / "apps" / "admin",
        Path(__file__).resolve().parents[1] / "admin",
    ]
    for admin_dir in candidate_dirs:
        if admin_dir.is_dir() and (admin_dir / "index.html").is_file():
            app.mount("/admin", StaticFiles(directory=str(admin_dir), html=True), name="admin")
            break

    return app


app = create_app()
