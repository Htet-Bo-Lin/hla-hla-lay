"""
Application Configuration Settings for Hla Hla Lay (လှလှလေး)
"""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Hla Hla Lay (လှလှလေး)"
    VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # Localization & Currency Standards
    DEFAULT_LOCALE: str = "my"
    SECONDARY_LOCALE: str = "en"
    DEFAULT_CURRENCY: str = "MMK"
    TIMEZONE: str = "Asia/Yangon"

    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ]

    # Database Configuration (PostgreSQL + PostGIS)
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/hlahlalay_db"
    DATABASE_SYNC_URL: str = "postgresql://postgres:postgres@localhost:5432/hlahlalay_db"

    # Supabase Decoupled Configuration
    SUPABASE_URL: str = "https://placeholder-project.supabase.co"
    SUPABASE_ANON_KEY: str = "placeholder_anon_key"
    SUPABASE_SERVICE_ROLE_KEY: str = "placeholder_service_key"
    SUPABASE_JWT_SECRET: str = "development_jwt_secret_min_32_characters_long_for_security"
    SUPABASE_STORAGE_BUCKET_PORTFOLIO: str = "artist-portfolios"
    SUPABASE_STORAGE_BUCKET_PRIVATE_CONSENT: str = "private-client-photos"
    SUPABASE_STORAGE_BUCKET_AVATARS: str = "user-avatars"

    # OpenAI API Configuration (Future Phase 2+)
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"

    def validate_production_config(self) -> None:
        """
        Fail safely on startup if production configuration is missing or uses
        development placeholders.
        """
        if not self.is_production:
            return

        errors = []
        if (
            not self.SUPABASE_JWT_SECRET
            or "development_jwt_secret" in self.SUPABASE_JWT_SECRET
            or "your_supabase_jwt_secret" in self.SUPABASE_JWT_SECRET
            or len(self.SUPABASE_JWT_SECRET) < 32
        ):
            errors.append("SUPABASE_JWT_SECRET must be set to a production secret (>= 32 chars).")
        if not self.DATABASE_SYNC_URL or "your_secure_password_here" in self.DATABASE_SYNC_URL:
            errors.append("DATABASE_SYNC_URL must be configured with valid production credentials.")
        if errors:
            raise RuntimeError("Invalid production configuration: " + " ".join(errors))


settings = Settings()
