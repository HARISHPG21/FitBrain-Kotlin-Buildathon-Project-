from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    GEMINI_API_KEY: str = ""
    USE_MOCK_DATA: bool = True
    GOOGLE_FIT_CLIENT_ID: str = ""
    GOOGLE_FIT_CLIENT_SECRET: str = ""
    SECRET_KEY: str = "fitbrain_secret"
    DATABASE_URL: str = "sqlite:///./fitbrain.db"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
