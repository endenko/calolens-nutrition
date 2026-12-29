"""Core application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the CaloLens FastAPI backend."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = Field(default="development")
    app_name: str = Field(default="CaloLens API")
    api_v1_prefix: str = Field(default="/api/v1")
    log_level: str = Field(default="INFO")
    allowed_origins: str = Field(default="http://localhost:3000,http://127.0.0.1:3000")

    # Supabase (configured in Phase 03)
    supabase_url: str | None = Field(default=None)
    supabase_anon_key: str | None = Field(default=None)
    supabase_service_role_key: str | None = Field(default=None)
    database_url: str | None = Field(default=None)
    calolens_db_path: str = Field(default="backend/calolens_local.db")

    # AI / VLM / Hugging Face provider (configured in Phases 06+)
    ai_vlm_provider: str = Field(default="unconfigured")
    gemini_api_key: str | None = Field(default=None)
    gemini_model: str = Field(default="gemini-3.5-flash-lite")
    openai_api_key: str | None = Field(default=None)
    openai_model: str = Field(default="gpt-4o-mini")
    openai_base_url: str = Field(default="https://api.openai.com/v1")
    hf_token: str | None = Field(default=None)
    hf_model_id: str = Field(default="VietTung04/vit-l-16-food-classifier")
    hf_fallback_model_id: str = Field(default="nateraw/food")
    hf_inference_base_url: str = Field(default="https://router.huggingface.co/hf-inference/models")
    hf_top_k: int = Field(default=5, ge=1, le=10)
    hf_device: str = Field(default="auto")
    hf_use_fp16: bool = Field(default=True)
    ai_request_timeout_seconds: int = Field(default=30, ge=5, le=120)
    ai_temperature: float = Field(default=0.1, ge=0.0, le=1.0)
    ai_preprocess_max_side_px: int = Field(default=1280, ge=320, le=2048)

    # Nutrition APIs (configured in Phase 04)
    usda_fdc_api_key: str | None = Field(default=None)
    open_food_facts_user_agent: str = Field(default="CaloLens/0.1")

    # Operational limits
    admin_api_key: str | None = Field(default=None)
    redis_url: str | None = Field(default=None)
    rate_limit_per_minute: int = Field(default=60, ge=1)
    max_upload_mb: int = Field(default=10, ge=1, le=50)

    @property
    def cors_origins(self) -> list[str]:
        """Parse comma-separated allowed origins."""
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
