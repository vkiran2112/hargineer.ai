"""
Configuration management for Hargineer.AI backend
Uses Pydantic Settings for type-safe environment variable handling
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "Hargineer.AI"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "dev" 

    # API
    API_PREFIX: str = "/api"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/hargineer"
    DATABASE_POOL_SIZE: int = 5
    DATABASE_MAX_OVERFLOW: int = 10
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_PERSONA_CACHE_TTL: int = 3600  # 1 hour
    REDIS_PERMISSION_CACHE_TTL: int = 900  # 15 minutes
    
    # AI Integration
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-sonnet-4-20250514"
    ANTHROPIC_MAX_TOKENS: int = 4096
    
    # Security
    SECRET_KEY: str = "CHANGE_THIS_IN_PRODUCTION"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # "json" or "text"
    
    # Performance
    API_RESPONSE_TIMEOUT_SECONDS: int = 30
    CRITICAL_NOTIFICATION_TIMEOUT_SECONDS: int = 15
    
    # AWS (for production deployment)
    AWS_REGION: str = "us-east-1"
    AWS_S3_BUCKET: str = ""  # For document storage
    AWS_CLOUDWATCH_LOG_GROUP: str = "/hargineer/backend"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra='ignore' 
    )


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
