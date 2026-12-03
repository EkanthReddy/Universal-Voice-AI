from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Universal Voice AI"
    environment: str = "development"
    database_url: str = "sqlite:///./voiceai.db"
    # Comma-separated browser origins allowed to call the API.
    # Keep empty by default; configure explicit origins when serving the frontend.
    cors_origins: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
