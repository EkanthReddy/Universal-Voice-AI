from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Universal Voice AI"
    environment: str = "development"
    database_url: str = "sqlite:///./voiceai.db"
    cors_origins: str = ""
    auth_secret_key: str = "development-only-secret-change-before-deploy-32"
    access_token_minutes: int = 30
    jwt_issuer: str = "universal-voice-ai"
    jwt_audience: str = "universal-voice-ai-api"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
