from pydantic_settings import BaseSettings
from typing import Optional, List
import os


class Settings(BaseSettings):
    # Application
    app_name: str = "Personalized Learning Platform"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str = "sqlite:///./learning_platform.db"
    redis_url: str = "redis://localhost:6379"
    neo4j_url: str = "bolt://localhost:7687"
    # For local development without Redis/Neo4j
    use_redis: bool = False
    use_neo4j: bool = False
    neo4j_user: str = "neo4j"
    neo4j_password: str = "password"
    
    # Security
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # AI/ML
    openai_api_key: Optional[str] = None
    huggingface_api_key: Optional[str] = None
    model_cache_dir: str = "./ml_models"
    
    # External APIs
    github_api_token: Optional[str] = None
    linkedin_api_key: Optional[str] = None
    
    # Content Sources
    youtube_api_key: Optional[str] = None
    coursera_api_key: Optional[str] = None
    udemy_api_key: Optional[str] = None
    
    # File Storage
    upload_dir: str = "./uploads"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    
    # Email
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    
    # CORS
    allowed_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "https://yourdomain.com"
    ]
    
    # Rate Limiting
    rate_limit_per_minute: int = 100
    
    # Background Tasks
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"
    
    # Monitoring
    sentry_dsn: Optional[str] = None
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()


# Database URLs
def get_database_url() -> str:
    return settings.database_url


def get_redis_url() -> str:
    return settings.redis_url


def get_neo4j_url() -> str:
    return settings.neo4j_url


# Security
def get_secret_key() -> str:
    return settings.secret_key


def get_algorithm() -> str:
    return settings.algorithm


# AI/ML Configuration
def get_ai_config():
    return {
        "openai_api_key": settings.openai_api_key,
        "huggingface_api_key": settings.huggingface_api_key,
        "model_cache_dir": settings.model_cache_dir
    }


# Content Sources Configuration
def get_content_sources_config():
    return {
        "youtube_api_key": settings.youtube_api_key,
        "coursera_api_key": settings.coursera_api_key,
        "udemy_api_key": settings.udemy_api_key
    } 