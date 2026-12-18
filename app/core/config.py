
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "Competitive Analysis API"

    DATABASE_URL: str

    GEMINI_API_KEY: str = ""

    N8N_WEBHOOK_URL: str = ""

    N8N_CALLBACK_SECRET: str

    SECRET_KEY: str

    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 59

    GOOGLE_CLIENT_ID: str

    GOOGLE_CLIENT_SECRET: str

    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/email/google/callback"

    TOKEN_ENCRYPTION_KEY: str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()
