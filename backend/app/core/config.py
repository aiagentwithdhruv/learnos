"""Application configuration via environment variables."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """All environment variables for LearnOS backend."""

    # --- Supabase ---
    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_ROLE_KEY: str
    DATABASE_URL: str

    # --- OpenAI ---
    OPENAI_API_KEY: str

    # --- Redis ---
    REDIS_URL: str = "redis://localhost:6379"

    # --- AWS S3 ---
    AWS_S3_CONTENT_BUCKET: str = "learnos-content-dev"
    AWS_S3_CERTIFICATES_BUCKET: str = "learnos-certificates-dev"
    AWS_S3_UPLOAD_BUCKET: str = "learnos-uploads-dev"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "us-east-1"

    # --- CloudFront ---
    CLOUDFRONT_DISTRIBUTION_ID: str = ""
    CLOUDFRONT_DOMAIN: str = ""
    CLOUDFRONT_KEY_PAIR_ID: str = ""

    # --- App ---
    APP_ENV: Literal["development", "staging", "production"] = "development"
    API_BASE_URL: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:3000"
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- Email (Resend) ---
    RESEND_API_KEY: str = ""

    # --- Feature flags ---
    ENABLE_GAMIFICATION: bool = False
    ENABLE_CERTIFICATES: bool = False
    ENABLE_DISCUSSIONS: bool = False
    ENABLE_VOICE_TUTOR: bool = False

    # --- Sentry ---
    SENTRY_DSN: str = ""

    # --- AI cost limits ---
    AI_DAILY_COST_LIMIT_USD: float = 50.0
    AI_TUTOR_MAX_MESSAGES_PER_MINUTE: int = 10

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def cors_origins(self) -> list[str]:
        if self.APP_ENV == "development":
            return ["http://localhost:3000", "http://localhost:8000"]
        return [self.FRONTEND_URL]


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()  # type: ignore[call-arg]
