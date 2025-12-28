"""Application configuration"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""

    # Application
    APP_NAME: str = "AI Comparison Aggregator"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/comparison_db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "https://*.railway.app"
    ]

    # OpenAI
    OPENAI_API_KEY: str = ""

    # Scraping
    SCRAPING_DELAY: int = 1
    MAX_CONCURRENT_REQUESTS: int = 10
    USER_AGENT: str = "Mozilla/5.0 (compatible; ComparisonBot/1.0)"

    # ML Models
    MODEL_UPDATE_INTERVAL: int = 86400  # 24 hours
    MODEL_PATH: str = "models"

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
