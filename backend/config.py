# ============================================================
# Configuration — loads from .env or environment variables
# ============================================================

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # ── Cosmos DB ──
    cosmos_endpoint: str = ""
    cosmos_key: str = ""
    cosmos_database: str = "fup"
    cosmos_container_prompts: str = "prompts"
    cosmos_container_signals: str = "signals"

    # ── Azure OpenAI ──
    azure_openai_endpoint: str = ""
    azure_openai_key: str = ""
    azure_openai_deployment: str = "gpt-4o"
    azure_openai_api_version: str = "2024-08-01-preview"
    azure_openai_use_ad_auth: bool = False

    # ── App ──
    app_env: str = "production"
    cors_origins: str = "http://localhost:8080,http://localhost:3000,http://localhost:8000,https://fup-demo-website.azurewebsites.net"

    # ── Admin ──
    admin_username: str = "admin"
    admin_password: str = ""      # Set via ADMIN_PASSWORD env var
    admin_api_key: str = ""       # Set via ADMIN_API_KEY env var (for API calls)

    # ── Site access gate ──
    site_password_enabled: bool = False   # Require password to access the site

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache()
def get_settings() -> Settings:
    return Settings()
