from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"
    secret_key: str = "change-me-in-prod"
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/incident_copilot"
    redis_url: str = "redis://localhost:6379/0"
    cors_origins: str = "http://localhost:3000"
    access_token_ttl_min: int = 15
    refresh_token_ttl_days: int = 7
    llm_provider: str = "ollama"
    llm_base_url: str = "http://localhost:11434/v1"
    llm_model: str = "llama3.1:8b"
    llm_api_key: str = ""
    mlflow_tracking_uri: str = "http://localhost:5000"
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dim: int = 384
    metrics_retention_days: int = 30
    logs_retention_days: int = 14
    demo_mode: bool = True
    allow_open_registration: bool = False

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
