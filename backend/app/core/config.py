"""Application configuration using Pydantic Settings."""

import json
from typing import Any

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    database_url: str = "postgresql://loanuser:loanpass@postgres:5432/loandb"

    # OpenAI
    openai_api_key: str | None = None

    # Authentication
    secret_key: str = "your-secret-key-change-in-production"
    access_token_expire_minutes: int = 30

    # Logging
    log_level: str = "INFO"
    log_format: str = "text"  # "json" or "text"
    log_file: str | None = None  # Path to log file, None for console only

    # Loan Policy Configuration
    # Default amount caps per country (in JSON format)
    # Example: {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}
    default_amount_caps: dict[str, int] = {
        "ES": 30000,
        "FR": 25000,
        "DE": 35000,
        "OTHER": 20000,
    }

    @field_validator("default_amount_caps", mode="before")
    @classmethod
    def parse_amount_caps(cls, v: Any) -> dict[str, int]:
        """Parse amount caps from JSON string or return dict as-is."""
        if isinstance(v, str):
            try:
                return json.loads(v)  # type: ignore[no-any-return]
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON format for default_amount_caps: {v}") from e
        return v  # type: ignore[no-any-return]

    # Datadog Integration (commented for future use)
    # datadog_enabled: bool = False
    # datadog_api_key: str | None = None
    # datadog_app_key: str | None = None  # Optional, only needed for some operations
    # datadog_host: str = "https://api.datadoghq.com"  # EU: https://api.datadoghq.eu
    # datadog_service: str = "loan-orchestrator"
    # datadog_env: str = "production"  # production, staging, development


# Singleton instance - import this in other modules
settings = Settings()
