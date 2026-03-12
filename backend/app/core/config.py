from __future__ import annotations

from typing import List, Union
from urllib.parse import urlparse

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    app_name: str = "AI Detector SaaS API"
    api_v1_prefix: str = "/api/v1"
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 60
    jwt_algorithm: str = "HS256"
    stripe_secret_key: str = ""
    stripe_price_free: str = ""
    stripe_price_student: str = ""
    stripe_price_pro: str = ""
    stripe_price_educator: str = ""
    database_url: str = "sqlite:///./app.db"
    cors_origins: List[str] = ["http://localhost:3000"]
    embedding_provider: str = "auto"
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    ai_classifier_provider: str = "auto"
    ai_classifier_model_name: str = "tdmills/roberta-ai-text-detector"
    huggingface_local_files_only: bool = True
    queue_provider: str = "local"
    redis_url: str = "redis://localhost:6379/0"
    vector_index_provider: str = "local"
    plagiarism_live_sources_enabled: bool = True
    plagiarism_search_provider: str = "duckduckgo"
    plagiarism_search_results_per_query: int = 4
    plagiarism_request_timeout_seconds: int = 8
    plagiarism_allow_reference_fallback: bool = True
    plagiarism_user_agent: str = "VeriTextBot/0.1 (+http://localhost)"
    plagiarism_excluded_domains: List[str] = [
        "openai.com",
        "chatgpt.com",
        "claude.ai",
        "anthropic.com",
        "gemini.google.com",
        "copilot.microsoft.com",
        "poe.com",
        "perplexity.ai",
        "character.ai",
    ]
    stripe_webhook_secret: str = ""
    stripe_webhook_verify: bool = False
    admin_email: str = "admin@veritext.local"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Union[str, List[str]]) -> List[str]:
        if isinstance(value, list):
            return value
        cleaned = value.strip().strip("[]")
        if not cleaned:
            return []
        return [item.strip().strip('"').strip("'") for item in cleaned.split(",")]

    @field_validator("plagiarism_excluded_domains", mode="before")
    @classmethod
    def parse_domain_list(cls, value: Union[str, List[str]]) -> List[str]:
        if isinstance(value, list):
            return [str(item).strip().lower() for item in value if str(item).strip()]
        cleaned = str(value).strip().strip("[]")
        if not cleaned:
            return []
        return [item.strip().strip('"').strip("'").lower() for item in cleaned.split(",") if item.strip()]


settings = Settings()
